// 1. Inisialisasi OpenTelemetry HARUS dijalankan paling pertama sebelum import express/http
const { initTracing, sleep, opentelemetry } = require('./tracing');
const tracer = initTracing('service-a-api-gateway');

const path = require('path');
const express = require('express');
const { httpGetJson } = require('./http-client');
const { SpanStatusCode } = opentelemetry;

const app = express();
const PORT = process.env.PORT_A || 3001;
const SERVICE_B_URL = process.env.SERVICE_B_URL || 'http://127.0.0.1:3002';
const JAEGER_UI_URL = process.env.JAEGER_UI_URL || 'http://localhost:16686';

app.use(express.json());
app.use(express.static(path.join(__dirname, '..', 'public')));

/**
 * SERVICE A: API Gateway / Frontend Entrypoint
 * Menerima request dari user/browser, lalu meneruskannya ke Service B (Order Service),
 * yang kemudian memanggil Service C (Payment/DB Service).
 */
app.get('/api/checkout', async (req, res) => {
  const startTime = Date.now();
  const mode = req.query.mode || 'normal';
  const delayMs = parseInt(req.query.delay || '2000', 10);
  const timeoutMs = parseInt(req.query.timeout || '1000', 10);
  const orderId = `ORD-${Math.floor(10000 + Math.random() * 90000)}`;

  const activeSpan = opentelemetry.trace.getActiveSpan();
  const traceId = activeSpan ? activeSpan.spanContext().traceId : null;

  if (activeSpan) {
    activeSpan.setAttributes({
      'app.service.role': 'api-gateway',
      'app.order.id': orderId,
      'app.simulation.mode': mode,
      'http.route': '/api/checkout',
    });
  }

  console.log(`[Service-A] Incoming /api/checkout (orderId=${orderId}, mode=${mode}, traceId=${traceId})`);

  try {
    // Step 1: Child span - Gateway Auth & Rate Limit Check
    await tracer.startActiveSpan('gateway.auth_and_ratelimit', async (authSpan) => {
      authSpan.setAttributes({
        'auth.method': 'Bearer-JWT',
        'auth.user_id': 'USR-9981',
        'ratelimit.remaining': 98,
      });
      await sleep(10);
      authSpan.end();
    });

    // Step 2: Panggil Service B (Order Service)
    const targetUrl = `${SERVICE_B_URL}/orders/create?mode=${encodeURIComponent(mode)}&delay=${delayMs}&timeout=${timeoutMs}&orderId=${encodeURIComponent(orderId)}`;
    const orderResponse = await httpGetJson(targetUrl);
    const totalDurationMs = Date.now() - startTime;

    // Jika Service B gagal (502/504 karena cascading failure dari Service C)
    if (orderResponse.statusCode >= 400) {
      const gatewayErr = new Error(
        `API Gateway Checkout Failed: Upstream Order Service returned HTTP ${orderResponse.statusCode}`
      );

      if (activeSpan) {
        activeSpan.recordException(gatewayErr);
        activeSpan.setStatus({
          code: SpanStatusCode.ERROR,
          message: gatewayErr.message,
        });
      }

      return res.status(orderResponse.statusCode).json({
        ok: false,
        traceId,
        jaegerTraceUrl: traceId ? `${JAEGER_UI_URL}/trace/${traceId}` : JAEGER_UI_URL,
        totalDurationMs,
        mode,
        orderId,
        gatewayService: 'service-a-api-gateway',
        message: 'Checkout gagal akibat Cascading Failure dari layanan di bawahnya (lihat trace di Jaeger UI).',
        traditionalLogView: [
          `[Service-A] ERROR 502/504: Checkout failed for ${orderId} after ${totalDurationMs}ms (Upstream error)`,
          `--> Log biasa di Service A hanya tahu Service B error, tanpa visibilitas langsung ke akar masalah di Service C!`,
        ],
        upstreamResponse: orderResponse.data,
      });
    }

    return res.status(200).json({
      ok: true,
      traceId,
      jaegerTraceUrl: traceId ? `${JAEGER_UI_URL}/trace/${traceId}` : JAEGER_UI_URL,
      totalDurationMs,
      mode,
      orderId,
      gatewayService: 'service-a-api-gateway',
      message:
        mode === 'latency'
          ? `Checkout berhasil tetapi lambat (${totalDurationMs}ms). Buka Jaeger Trace untuk melihat span Service C yang membengkak!`
          : `Checkout berhasil dengan cepat (${totalDurationMs}ms). Semua layanan sehat!`,
      traditionalLogView:
        mode === 'latency'
          ? [
              `[Service-A] INFO: GET /api/checkout completed in ${totalDurationMs}ms (status=200)`,
              `--> Log biasa hanya menunjukkan request lambat (${totalDurationMs}ms), tapi tidak merinci berapa ms di Gateway, Order Service, atau Payment DB!`,
            ]
          : [`[Service-A] INFO: GET /api/checkout completed in ${totalDurationMs}ms (status=200)`],
      upstreamResponse: orderResponse.data,
    });
  } catch (err) {
    const totalDurationMs = Date.now() - startTime;
    if (activeSpan) {
      activeSpan.recordException(err);
      activeSpan.setStatus({
        code: SpanStatusCode.ERROR,
        message: err.message,
      });
    }

    return res.status(500).json({
      ok: false,
      traceId,
      jaegerTraceUrl: traceId ? `${JAEGER_UI_URL}/trace/${traceId}` : JAEGER_UI_URL,
      totalDurationMs,
      mode,
      orderId,
      error: err.message,
    });
  }
});

/**
 * Endpoint untuk mengecek status ketiga service + Jaeger UI dari dashboard
 */
app.get('/api/status', async (req, res) => {
  const results = {
    serviceA: { status: 'UP', port: PORT },
    serviceB: { status: 'DOWN', port: 3002 },
    serviceC: { status: 'DOWN', port: 3003 },
    jaegerUi: { status: 'DOWN', url: JAEGER_UI_URL },
  };

  try {
    const b = await httpGetJson(`${SERVICE_B_URL}/health`, 1500);
    if (b.statusCode === 200) results.serviceB.status = 'UP';
  } catch (_) {}

  try {
    const c = await httpGetJson(`http://127.0.0.1:3003/health`, 1500);
    if (c.statusCode === 200) results.serviceC.status = 'UP';
  } catch (_) {}

  try {
    const j = await httpGetJson(`http://127.0.0.1:16686/api/services`, 1500);
    if (j.statusCode === 200) results.jaegerUi.status = 'UP';
  } catch (_) {}

  res.json(results);
});

app.listen(PORT, () => {
  console.log(`[Service-A: API Gateway & UI] Dashboard ready at http://localhost:${PORT}`);
});
