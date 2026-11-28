// 1. Inisialisasi OpenTelemetry HARUS dijalankan paling pertama sebelum import express/http
const { initTracing, sleep, opentelemetry } = require('./tracing');
const tracer = initTracing('service-c-payment-db');

const express = require('express');
const { SpanStatusCode } = opentelemetry;

const app = express();
const PORT = process.env.PORT_C || 3003;

app.use(express.json());

/**
 * SERVICE C: Payment & Database Service
 * Endpoint ini berada di ujung rantai (Service A -> Service B -> Service C).
 * Di sini kita mensimulasikan:
 * - mode=normal  : Query database & payment gateway berjalan cepat (~40ms)
 * - mode=latency : Terjadi bottleneck / sleep(delay) pada query database / payment gateway (default 2000ms)
 * - mode=error   : Terjadi kegagalan fatal (throw Error / HTTP 500) yang memicu cascading failure ke Service B & A
 * - mode=timeout : Service C lambat (sleep 2500ms) sementara Service B punya batas timeout (misal 1000ms)
 */
app.get('/payments/charge', async (req, res) => {
  const mode = req.query.mode || 'normal';
  const delayMs = parseInt(req.query.delay || '2000', 10);
  const orderId = req.query.orderId || `ORD-${Math.floor(1000 + Math.random() * 9000)}`;
  const amount = parseInt(req.query.amount || '250000', 10);

  const activeSpan = opentelemetry.trace.getActiveSpan();
  if (activeSpan) {
    activeSpan.setAttributes({
      'app.service.role': 'payment-and-database',
      'app.order.id': orderId,
      'app.payment.amount_idr': amount,
      'app.simulation.mode': mode,
      'app.simulation.delay_ms': mode === 'latency' || mode === 'timeout' ? delayMs : 0,
    });
  }

  console.log(`[Service-C] Processing payment for ${orderId} (mode=${mode})`);

  try {
    // Step 1: Child span - Verify customer account in DB (normal fast query)
    await tracer.startActiveSpan('db.query: SELECT account FROM users', async (dbSpan) => {
      dbSpan.setAttributes({
        'db.system': 'postgresql',
        'db.statement': `SELECT id, balance, status FROM accounts WHERE order_ref = '${orderId}' LIMIT 1`,
        'db.operation': 'SELECT',
      });
      await sleep(15);
      dbSpan.end();
    });

    // Step 2: Child span - Payment Gateway & Core Transaction (di sinilah bottleneck / failure terjadi)
    await tracer.startActiveSpan('payment.gateway: authorize_and_capture', async (paySpan) => {
      paySpan.setAttributes({
        'payment.provider': 'midtrans-mock-gateway',
        'payment.order_id': orderId,
        'payment.amount': amount,
        'simulation.mode': mode,
      });

      if (mode === 'latency' || mode === 'timeout') {
        paySpan.addEvent('WARNING: Database table lock / slow upstream payment provider detected', {
          'bottleneck.duration_ms': delayMs,
          'bottleneck.reason': 'Unindexed query & connection pool contention on Service C',
        });
        console.warn(`[Service-C] Simulating latency bottleneck: sleeping for ${delayMs}ms...`);
        await sleep(delayMs);
      } else if (mode === 'error') {
        // Simulasi sedikit waktu tunggu lalu throw error
        await sleep(45);
        const err = new Error('FATAL_DB_CONNECTION_RESET: Connection pool exhausted on primary payment database (max_connections=100 reached)');
        err.code = 'ECONNRESET_DB_POOL';

        paySpan.recordException(err);
        paySpan.setStatus({
          code: SpanStatusCode.ERROR,
          message: err.message,
        });
        paySpan.addEvent('ROOT_CAUSE_EXCEPTION', {
          'error.type': err.code,
          'error.message': err.message,
          'service.origin': 'service-c-payment-db',
        });
        paySpan.end();
        throw err;
      } else {
        // Normal mode (~25ms)
        await sleep(25);
      }

      paySpan.addEvent('Payment authorized successfully');
      paySpan.end();
    });

    // Step 3: Child span - Commit transaction ledger
    await tracer.startActiveSpan('db.query: INSERT INTO payment_ledger', async (ledgerSpan) => {
      ledgerSpan.setAttributes({
        'db.system': 'postgresql',
        'db.statement': `INSERT INTO payment_ledger (order_id, amount, status) VALUES ('${orderId}', ${amount}, 'PAID')`,
        'db.operation': 'INSERT',
      });
      await sleep(12);
      ledgerSpan.end();
    });

    return res.status(200).json({
      service: 'service-c-payment-db',
      status: 'PAID',
      orderId,
      amount,
      mode,
      simulatedDelayMs: mode === 'latency' || mode === 'timeout' ? delayMs : 0,
      transactionId: `TXN-${Date.now()}`,
    });
  } catch (err) {
    console.error(`[Service-C] ERROR processing payment for ${orderId}: ${err.message}`);
    if (activeSpan) {
      activeSpan.recordException(err);
      activeSpan.setStatus({
        code: SpanStatusCode.ERROR,
        message: err.message,
      });
    }

    return res.status(500).json({
      service: 'service-c-payment-db',
      status: 'FAILED',
      orderId,
      error: err.message,
      errorCode: err.code || 'PAYMENT_INTERNAL_ERROR',
    });
  }
});

app.get('/health', (req, res) => {
  res.json({ service: 'service-c-payment-db', status: 'UP', port: PORT });
});

app.listen(PORT, () => {
  console.log(`[Service-C: Payment/DB] Listening on http://localhost:${PORT}`);
});
