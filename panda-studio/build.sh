#!/usr/bin/env bash
# Komplette Pipeline: Screens -> Blender-Szene -> Render -> Audio -> Compositing -> MP4
# Voraussetzungen: pip install bpy==5.3.1 numpy pillow ; ffmpeg
# Fortsetzen: bereits gerenderte Frames werden übersprungen.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build out

if [ ! -f build/voice_orig.wav ]; then
  echo "Sprachspur fehlt: build/voice_orig.wav (z. B. ffmpeg -i video.mp4 -vn -ac 1 -ar 48000 build/voice_orig.wav)"
  exit 1
fi

python3 screens.py                       # animierte Bildschirm-Inhalte
python3 world.py                         # Blender-Szene + Animation -> build/scene.blend
SAMPLES="${SAMPLES:-10}" python3 render.py   # Cycles-Render -> build/frames
python3 audio.py                         # Stimme + SFX + Musik -> build/mix.wav
python3 compose.py                       # Karten, Untertitel, Übergänge -> build/final

ffmpeg -v error -y -framerate 30 -i build/final/c_%04d.png -i build/mix.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -level 4.2 \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  out/nvidia_news_studio_v2.mp4
echo "fertig: out/nvidia_news_studio_v2.mp4"
