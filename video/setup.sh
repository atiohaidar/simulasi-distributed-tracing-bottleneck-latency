#!/bin/bash
# Pasang alat sekali per mesin: HyperFrames + GSAP (npm) dan suara Kokoro (Python).
# Semuanya berjalan di mesin ini; tidak ada teks naskah yang dikirim ke layanan luar.
# Model suara Kokoro diunduh HyperFrames ke ~/.cache/hyperframes/tts/ saat klip pertama dibuat.
set -e
cd "$(dirname "$0")"
if [ -f package-lock.json ]; then npm ci; else npm install; fi
python3 -m venv tts-venv
tts-venv/bin/pip install -q kokoro-onnx==0.6.1 soundfile==0.14.0
echo "Siap. Lanjut: ./build.sh contoh check"
