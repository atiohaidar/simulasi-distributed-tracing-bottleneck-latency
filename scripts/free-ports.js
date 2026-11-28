const { execSync } = require('child_process');

/**
 * Otomatis membersihkan port 3001, 3002, 3003 jika masih ada proses Node lama yang nyangkut
 * agar `npm start` tidak pernah terkena error EADDRINUSE.
 */
const ports = [3001, 3002, 3003];

for (const port of ports) {
  try {
    if (process.platform === 'win32') {
      const output = execSync(`netstat -ano | findstr :${port}`, { encoding: 'utf8' });
      const lines = output.split(/\r?\n/).filter((l) => l.includes('LISTENING'));
      for (const line of lines) {
        const parts = line.trim().split(/\s+/);
        const pid = parts[parts.length - 1];
        if (pid && pid !== '0' && Number(pid) !== process.pid) {
          console.log(`[Prestart] Freeing port ${port} (stopping previous process PID ${pid})...`);
          try {
            execSync(`taskkill /PID ${pid} /F`, { stdio: 'ignore' });
          } catch (_) {}
        }
      }
    }
  } catch (_) {
    // Port is already free
  }
}
