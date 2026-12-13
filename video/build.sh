#!/bin/bash
# Bangun satu video dari sumbernya.
#   ./build.sh <nama> check            suara + halaman + pemeriksaan HyperFrames
#   ./build.sh <nama> stills 3,12,20   seperti check, lalu gambar diam pada detik itu (lembar kontak)
#   ./build.sh <nama> render           seperti check, lalu MP4 ke out/vid-<nama>.mp4
# <nama>: make_<nama>.py menulis halaman ke vid-<nama>/index.html; naskah suara ada di vid-<nama>/voices.json.
set -e
cd "$(dirname "$0")"
N=$1; MODE=${2:-check}
[ -f "make_$N.py" ] || { echo "Tidak ada make_$N.py"; exit 1; }
export DO_NOT_TRACK=1 HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_PYTHON="$PWD/tts-venv/bin/python"
P="vid-$N"
mkdir -p "$P/assets" out
[ -f "$P/voices.json" ] || { echo "Tidak ada $P/voices.json"; exit 1; }
# Berkas proyek HyperFrames, dibuat sekali kalau belum ada.
[ -f "$P/hyperframes.json" ] || cat > "$P/hyperframes.json" <<JSON
{
  "\$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
  "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
  "paths": {
    "blocks": "compositions",
    "components": "compositions/components",
    "assets": "assets"
  },
  "media": {
    "autoProxy": true
  }
}
JSON
[ -f "$P/meta.json" ] || printf '{\n  "id": "%s",\n  "name": "%s",\n  "createdAt": "%s"\n}' "$P" "$P" "$(date -u +%Y-%m-%dT%H:%M:%S.000Z)" > "$P/meta.json"
[ -f "$P/package.json" ] || cat > "$P/package.json" <<JSON
{
  "name": "$P",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "npx --yes hyperframes@0.10.15 preview",
    "check": "npx --yes hyperframes@0.10.15 check",
    "render": "npx --yes hyperframes@0.10.15 render"
  }
}
JSON
cp node_modules/gsap/dist/gsap.min.js "$P/assets/gsap.min.js"
python3 voice.py "$P"
python3 "make_$N.py"
( cd "$P" && npx hyperframes check )
case "$MODE" in
  stills) ( cd "$P" && npx hyperframes snapshot --at "$3" ) ;;
  render) ( cd "$P" && npx hyperframes render -o "$PWD/../out/$P.mp4" --fps 30 --quality standard ) ;;
esac
