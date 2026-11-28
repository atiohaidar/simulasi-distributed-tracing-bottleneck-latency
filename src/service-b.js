// 1. Inisialisasi OpenTelemetry HARUS dijalankan paling pertama sebelum import express/http
const { initTracing, sleep, opentelemetry } = require('./tracing');
const tracer = initTracing('service-b-order-service');

const express = require('express');
const { httpGetJson } = require('./http-client');
const { SpanStatusCode } = opentelemetry;

const app = express();
const PORT = process.env.PORT_B || 3002;
const SERVICE_C_URL = process.env.SERVICE_C_URL || 'http://127.0.0.1:3003';

app.use(express.json());

/**
 * SERVICE B: Order Service
 * Menerima request dari Service A (API Gateway), melakukan validasi order & reservasi stok,
 * lalu memanggil Service C (Payment/Database).
 */
app.get('/orders/create', async (req, res) => {
  const mode = req.query.mode || 'normal';
  const delayMs = parseInt(req.query.delay || '2000', 10);
  const timeoutMs = parseInt(req.query.timeout || '0', 10);
  const orderId = req.query.orderId || `ORD-${Math.floor(1000 + Math.random() * 9000)}`;

  const activeSpan = opentelemetry.trace.getActiveSpan();
  if (activeSpan) {
    activeSpan.setAttributes({
      'app.service.role': 'order-orchestrator',
      'app.order.id': orderId,
      'app.simulation.mode': mode,
    });
  }

  console.log(`[Service-B] Creating order ${orderId} (mode=${mode}) -> calling Service C`);

  try {
    // Step 1: Child span - Validasi payload order & reservasi stok lokal
    await tracer.startActiveSpan('order.validation_and_inventory_lock', async (valSpan) => {
      valSpan.setAttributes({
        'order.id': orderId,
        'inventory.warehouse': 'WH-JAKARTA-01',
        'inventory.reserved': true,
      });
      await sleep(18);
      valSpan.addEvent('Order validated and inventory locked');
      valSpan.end();
    });

    // Step 2: Panggil Service C (Payment & Database Service)
    const targetUrl = `${SERVICE_C_URL}/payments/charge?mode=${encodeURIComponent(mode)}&delay=${delayMs}&orderId=${encodeURIComponent(orderId)}`;
    const effectiveTimeout = mode === 'timeout' ? (timeoutMs > 0 ? timeoutMs : 1000) : 0;

    const paymentResponse = await httpGetJson(targetUrl, effectiveTimeout);

    // Jika Service C mengembalikan HTTP 500 -> Cascading Failure di Service B!
    if (paymentResponse.statusCode >= 400) {
      const cascadeErr = new Error(
        `Cascading Failure in Order Service: Downstream Payment Service (Service C) returned HTTP ${paymentResponse.statusCode} (${paymentResponse.data.errorCode || 'UNKNOWN'})`
      );
      cascadeErr.code = 'DOWNSTREAM_PAYMENT_FAILURE';

      if (activeSpan) {
        activeSpan.recordException(cascadeErr);
        activeSpan.setStatus({
          code: SpanStatusCode.ERROR,
          message: cascadeErr.message,
        });
        activeSpan.addEvent('CASCADING_FAILURE_DETECTED', {
          'downstream.service': 'service-c-payment-db',
          'downstream.http_status': paymentResponse.statusCode,
          'downstream.error': paymentResponse.data.error || 'Unknown error',
        });
      }

      console.error(`[Service-B] Cascading failure for ${orderId}: Service C failed with ${paymentResponse.statusCode}`);
      return res.status(502).json({
        service: 'service-b-order-service',
        status: 'ORDER_ABORTED_CASCADING_FAILURE',
        orderId,
        error: cascadeErr.message,
        downstreamCause: paymentResponse.data,
      });
    }

    // Step 3: Child span - Finalisasi status order setelah pembayaran sukses
    await tracer.startActiveSpan('order.finalize_status', async (finSpan) => {
      finSpan.setAttributes({
        'order.id': orderId,
        'order.final_status': 'CONFIRMED',
      });
      await sleep(10);
      finSpan.end();
    });

    return res.status(200).json({
      service: 'service-b-order-service',
      status: 'ORDER_CONFIRMED',
      orderId,
      payment: paymentResponse.data,
    });
  } catch (err) {
    // Menangkap network error atau timeout (misalnya mode=timeout)
    console.error(`[Service-B] Exception while calling Service C for ${orderId}: ${err.message}`);
    if (activeSpan) {
      activeSpan.recordException(err);
      activeSpan.setStatus({
        code: SpanStatusCode.ERROR,
        message: err.message,
      });
      activeSpan.addEvent('DOWNSTREAM_TIMEOUT_OR_NETWORK_ERROR', {
        'error.code': err.code || 'NETWORK_ERR',
        'error.message': err.message,
      });
    }

    const httpStatus = err.code === 'ETIMEDOUT' ? 504 : 502;
    return res.status(httpStatus).json({
      service: 'service-b-order-service',
      status: err.code === 'ETIMEDOUT' ? 'GATEWAY_TIMEOUT_WAITING_FOR_SERVICE_C' : 'BAD_GATEWAY',
      orderId,
      error: err.message,
      errorCode: err.code || 'UPSTREAM_ERROR',
    });
  }
});

app.get('/health', (req, res) => {
  res.json({ service: 'service-b-order-service', status: 'UP', port: PORT });
});

app.listen(PORT, () => {
  console.log(`[Service-B: Order Service] Listening on http://localhost:${PORT}`);
});
