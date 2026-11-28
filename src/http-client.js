const http = require('http');

/**
 * Helper HTTP GET request berbasis native `http` module agar ter-instrumentasi
 * secara otomatis oleh @opentelemetry/instrumentation-http (mengirim header `traceparent`).
 */
function httpGetJson(urlStr, timeoutMs = 0) {
  return new Promise((resolve, reject) => {
    const req = http.get(urlStr, (res) => {
      let rawData = '';
      res.on('data', (chunk) => {
        rawData += chunk;
      });
      res.on('end', () => {
        let parsed = {};
        try {
          parsed = rawData ? JSON.parse(rawData) : {};
        } catch (err) {
          parsed = { raw: rawData };
        }
        resolve({
          statusCode: res.statusCode,
          headers: res.headers,
          data: parsed,
        });
      });
    });

    if (timeoutMs > 0) {
      req.setTimeout(timeoutMs, () => {
        const timeoutErr = new Error(`Upstream request timed out after ${timeoutMs}ms (${urlStr})`);
        timeoutErr.code = 'ETIMEDOUT';
        req.destroy(timeoutErr);
      });
    }

    req.on('error', (err) => {
      reject(err);
    });
  });
}

module.exports = { httpGetJson };
