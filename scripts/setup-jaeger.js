const { execSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const JAEGER_VERSION = '1.76.0';
const binDir = path.join(__dirname, '..', 'bin');
const targetDir = path.join(binDir, `jaeger-${JAEGER_VERSION}-windows-amd64`);
const jaegerExe = path.join(targetDir, 'jaeger-all-in-one.exe');

if (fs.existsSync(jaegerExe)) {
  console.log(`[Setup Jaeger] Already installed at: ${jaegerExe}`);
  process.exit(0);
}

if (process.platform !== 'win32') {
  console.log('[Setup Jaeger] Script ini khusus untuk Windows.');
  console.log('[Setup Jaeger] Untuk macOS/Linux, silakan gunakan `docker-compose up --build` atau download binary Jaeger untuk OS Anda dari:');
  console.log(`https://github.com/jaegertracing/jaeger/releases/tag/v${JAEGER_VERSION}`);
  process.exit(0);
}

const downloadUrl = `https://github.com/jaegertracing/jaeger/releases/download/v${JAEGER_VERSION}/jaeger-${JAEGER_VERSION}-windows-amd64.zip`;
const zipPath = path.join(binDir, 'jaeger.zip');

console.log(`[Setup Jaeger] Downloading Jaeger v${JAEGER_VERSION} for Windows...`);
console.log(`[Setup Jaeger] URL: ${downloadUrl}`);

fs.mkdirSync(binDir, { recursive: true });

try {
  execSync(
    `powershell -NoProfile -Command "Invoke-WebRequest -Uri '${downloadUrl}' -OutFile '${zipPath}'; Expand-Archive -Path '${zipPath}' -DestinationPath '${binDir}' -Force; Remove-Item '${zipPath}'"`,
    { stdio: 'inherit' }
  );

  // Hapus binary tambahan yang tidak dipakai agar hemat disk space (~250MB)
  const unusedFiles = [
    'example-hotrod.exe',
    'jaeger-collector.exe',
    'jaeger-ingester.exe',
    'jaeger-query.exe',
  ];
  for (const file of unusedFiles) {
    const filePath = path.join(targetDir, file);
    if (fs.existsSync(filePath)) {
      fs.unlinkSync(filePath);
    }
  }

  console.log(`[Setup Jaeger] Done! Binary ready at: ${jaegerExe}`);
} catch (err) {
  console.error('[Setup Jaeger] Failed to download/extract Jaeger:', err.message);
  process.exit(1);
}
