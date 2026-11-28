const { httpGetJson } = require('../src/http-client');

const GATEWAY_URL = process.env.SERVICE_A_URL || 'http://127.0.0.1:3001';

async function runScenario(title, query) {
  console.log('\n======================================================================');
  console.log(`SCENARIO: ${title}`);
  console.log(`Request : GET ${GATEWAY_URL}/api/checkout?${query}`);
  console.log('----------------------------------------------------------------------');

  const start = Date.now();
  const res = await httpGetJson(`${GATEWAY_URL}/api/checkout?${query}`);
  const elapsed = Date.now() - start;

  console.log(`HTTP Status    : ${res.statusCode}`);
  console.log(`Total Duration : ${elapsed} ms`);
  console.log(`Trace ID       : ${res.data.traceId}`);
  console.log(`Jaeger URL     : ${res.data.jaegerTraceUrl}`);
  console.log(`Message        : ${res.data.message}`);
  return res.data;
}

async function main() {
  console.log('Starting automated Distributed Tracing traffic simulation...');
  await runScenario('1. Normal Flow (Healthy End-to-End)', 'mode=normal');
  await runScenario('2. Latency Bottleneck (Service C sleep 2000ms)', 'mode=latency&delay=2000');
  await runScenario('3. Cascading Failure (Service C DB/Payment Error 500)', 'mode=error');
  await runScenario('4. Cascading Timeout (Service B 1000ms Timeout vs Service C 2500ms Delay)', 'mode=timeout&delay=2500&timeout=1000');
  console.log('\n======================================================================');
  console.log('All 4 scenarios executed! Open Jaeger UI at: http://localhost:16686');
  console.log('======================================================================\n');
}

main().catch((err) => {
  console.error('Simulation failed. Make sure services are running (`npm start`):', err.message);
  process.exit(1);
});
