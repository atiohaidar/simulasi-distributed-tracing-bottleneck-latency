#!/usr/bin/env python3
"""Buat klip suara satu video dari <proyek>/voices.json, lalu cocokkan panjangnya.

    python3 voice.py vid-contoh            # buat klip yang belum ada, lalu cek panjang semua klip
    python3 voice.py vid-contoh --force    # buat ulang semua klip
    python3 voice.py vid-contoh --update   # tulis panjang hasil ukur ke voices.json

Waktu di generator (make_*.py) dihitung dari panjang klip. Kalau panjang hasil ukur berbeda dari
"seconds" di voices.json, skrip ini berhenti dengan kode 1: betulkan angka di generator dulu.
"""
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOLERANCE = 0.03  # detik


def seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 1:
        sys.exit(__doc__)
    project = HERE / args[0]
    spec_path = project / "voices.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    assets = project / "assets"
    assets.mkdir(exist_ok=True)
    env = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_SKIP_SKILLS="1",
               HYPERFRAMES_PYTHON=str(HERE / "tts-venv" / "bin" / "python"))
    bad = 0
    for clip in spec["clips"]:
        out = assets / f'{clip["id"]}.wav'
        if "--force" in flags or not out.exists():
            cmd = ["npx", "hyperframes", "tts", clip["text"], "--voice", clip["voice"], "--output", str(out), "--json"]
            if "speed" in clip:
                cmd += ["--speed", str(clip["speed"])]
            done = subprocess.run(cmd, cwd=HERE, env=env, capture_output=True, text=True)
            if done.returncode != 0 or not out.exists():
                sys.exit(f'Gagal membuat {out.name}:\n{done.stdout}\n{done.stderr}')
        got = round(seconds(out), 3)
        want = clip.get("seconds")
        ok = want is not None and abs(got - want) <= TOLERANCE
        if "--update" in flags:
            clip["seconds"] = got
        elif not ok:
            bad += 1
        print(f'{"ok  " if ok else "BEDA"} {clip["id"]:5} {clip["voice"]:11} {got:7.3f} s (tercatat {want})')
    if "--update" in flags:
        spec_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("voices.json diperbarui. Samakan angka panjang klip di generator.")
    elif bad:
        sys.exit(f"{bad} klip panjangnya berbeda dari voices.json. Waktu di generator perlu disesuaikan.")


if __name__ == "__main__":
    main()
