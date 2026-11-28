const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const http = require('http');

const jaegerExe = path.join(
  __dirname,
  '..',
  'bin',
  'jaeger-1.76.0-windows-amd64',
  'jaeger-all-in-one.exe'
);

function checkJaegerAlreadyRunning() {
  return new Promise((resolve) => {
    const req = http.get('http://127.0.0.1:16686/api/services', (res) => {
      resolve(res.statusCode === 200);
    });
    req.on('error', () => resolve(false));
    req.setTimeout(1000, () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function main() {
  const alreadyUp = await checkJaegerAlreadyRunning();
  if (alreadyUp) {
    console.log('[Jaeger] Jaeger UI is already running at http://localhost:16686');
    // Keep process alive quietly so concurrently doesn't exit if configured with kill-others
    setInterval(() => {}, 60000);
    return;
  }

  if (!fs.existsSync(jaegerExe)) {
    console.error(`[Jaeger] Binary not found at: ${jaegerExe}`);
    console.error('[Jaeger] Run `npm run setup:jaeger` first to automatically download Jaeger for Windows.');
    process.exit(1);
  }

  console.log('[Jaeger] Starting Jaeger All-in-One (Native Windows Binary, No Docker)...');
  console.log('[Jaeger] Dashboard UI : http://localhost:16686');
  console.log('[Jaeger] OTLP HTTP    : http://localhost:4318');

  const child = spawn(jaegerExe, ['--collector.otlp.enabled=true'], {
    stdio: 'inherit',
  });

  child.on('exit', (code) => {
    console.log(`[Jaeger] Exited with code ${code}`);
    process.exit(code || 0);
  });
}

main();
