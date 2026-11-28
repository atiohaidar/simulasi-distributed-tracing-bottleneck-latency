const { NodeSDK } = require('@opentelemetry/sdk-node');
const { OTLPTraceExporter } = require('@opentelemetry/exporter-trace-otlp-http');
const { getNodeAutoInstrumentations } = require('@opentelemetry/auto-instrumentations-node');
const { Resource } = require('@opentelemetry/resources');
const { SimpleSpanProcessor } = require('@opentelemetry/sdk-trace-base');
const opentelemetry = require('@opentelemetry/api');

/**
 * Inisialisasi OpenTelemetry SDK untuk masing-masing microservice.
 * Menggunakan SimpleSpanProcessor agar trace langsung muncul (real-time) di Jaeger UI tanpa delay batching.
 */
function initTracing(serviceName) {
  const otlpEndpoint = process.env.OTEL_EXPORTER_OTLP_ENDPOINT || 'http://127.0.0.1:4318/v1/traces';

  const traceExporter = new OTLPTraceExporter({
    url: otlpEndpoint,
  });

  const sdk = new NodeSDK({
    resource: new Resource({
      'service.name': serviceName,
      'service.version': '1.0.0',
      'deployment.environment': 'prototype-local',
    }),
    spanProcessor: new SimpleSpanProcessor(traceExporter),
    instrumentations: [
      getNodeAutoInstrumentations({
        '@opentelemetry/instrumentation-fs': { enabled: false },
        '@opentelemetry/instrumentation-dns': { enabled: false },
        '@opentelemetry/instrumentation-net': { enabled: false },
      }),
    ],
  });

  sdk.start();

  process.on('SIGTERM', () => {
    sdk.shutdown().finally(() => process.exit(0));
  });

  return opentelemetry.trace.getTracer(serviceName, '1.0.0');
}

/**
 * Helper untuk membuat async delay (simulasi latency/sleep)
 */
function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

module.exports = {
  initTracing,
  sleep,
  opentelemetry,
};
