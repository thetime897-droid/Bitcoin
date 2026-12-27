#!/bin/bash
# Story-Stil, alles in einem Werkzeug:  tools/story.sh NAME COMPOSITION WORLDS.py BEFEHL …
#   welt                       Orte bauen                 ton       Plan + Ton (examples/NAME.json)
#   check sek,sek,… [breite]   Standbilder mit Welt, Panda, Grafik → $W/st/sheet*.png (inkl. Typprüfung)
#   bg                         alle Weltbilder rendern    video ZIEL.mp4   Endvideo + Messwerte
# Beispiel: tools/story.sh kreislauf KreislaufShort worlds4.py check 0,2.6,9
set -e
N=$1 C=$2 O=$3 X=$4 A=$5; P=$(cd "$(dirname "$0")/.." && pwd); R=$P/remotion; W=${STORY_WORK:-/tmp/claude-0/story}/$N; Q=$R/public/$N; mkdir -p "$W/pub"; cd "$P"; I=src/puppet/entry_$N.tsx; [ -f "$R/$I" ] || I=src/puppet/index.tsx
CH=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | head -1); BPY=${BPY:-/tmp/claude-0/bpyenv/bin/python}
frames() { python3 -c "import json;print(json.load(open('$Q/plan.json'))['frames'])"; }
bundle() { rm -rf "$W/b" "$W/pub"; mkdir -p "$W/pub/$N"; cp -r "$R"/public/{fox,actor,quant} "$W/pub/"; cp "$Q/audio.wav" "$W/pub/$N/"; (cd "$R"; npx remotion bundle $I --out-dir="$W/b" --public-dir="$W/pub" --log=error >/dev/null); ln -s "$1" "$W/b/public/$N/bg"; }
case $X in
welt) "$BPY" tools/blender/"$O" "$W/welt";;
ton) python3 tools/prep_story.py "examples/$N.json";;
check) rm -rf "$W/w" "$W/st"; mkdir -p "$W/w" "$W/st"; IFS=, read -ra T <<< "$A"
  for i in 0 1 2 3; do L=""; for ((j=i;j<${#T[@]};j+=4)); do L="$L,${T[j]}"; done; if [ -n "$L" ]; then LP_NUM_THREADS=1 python3 tools/storyrender.py "$W/welt" "$Q/plan.json" "$W/w" --at "${L:1}" >/dev/null & fi; done
  (cd "$R"; npx tsc --noEmit --jsx react-jsx --esModuleInterop --skipLibCheck --resolveJsonModule --module esnext --moduleResolution bundler --target es2020 $I || true) & wait
  bundle "$W/w"; F=$(python3 -c "print(','.join(str(int(float(x)*30)) for x in '$A'.split(',')))")
  (cd "$R"; node sheet.cjs "$W/b" "$C" "$W/st" "$F" "$(python3 -c "print(${6:-300}/1080)")" 2>&1 | grep -v -i memory || true); python3 tools/story_sheet.py "$W/st" 8; ls "$W"/st/sheet*.png;;
bg) mkdir -p "$Q/bg"; F=$(frames); for a in 0 1 2 3; do LP_NUM_THREADS=1 python3 tools/storyrender.py "$W/welt" "$Q/plan.json" "$Q/bg" --frames $a:$F --step 4 >/dev/null & done; wait; echo "$(ls "$Q/bg" | wc -l) von $F Bildern";;
video) F=$(frames); [ "$(ls "$Q/bg" | wc -l)" -ge "$F" ] || { echo "Weltbilder fehlen: erst bg"; exit 1; }; bundle "$Q/bg"; H=$((F/2)); cd "$R"
  for h in "a 0 $((H-1))" "b $H $((F-1))"; do set -- $h; npx remotion render "$W/b" "$C" "$W/$1.mp4" --frames=$2-$3 --muted --browser-executable="$CH" --concurrency=2 --crf=16 --log=error & done; wait
  cd "$P"; printf "file $W/a.mp4\nfile $W/b.mp4\n" > "$W/l.txt"
  ffmpeg -y -v error -f concat -safe 0 -i "$W/l.txt" -i "$Q/audio.wav" -map 0:v -map 1:a -r 30 -c:v libx264 -preset veryfast -crf 20 -maxrate 4600k -bufsize 9200k -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$A"
  echo "Bilder: $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$A") von $F"
  ffmpeg -hide_banner -nostats -i "$A" -af ebur128=peak=true:framelog=quiet -vf "scale=270:-2,blackdetect=d=0.05,freezedetect=n=-55dB:d=0.4" -f null - 2>&1 | grep -E "I:|Peak:|black_|freeze_";;
*) sed -n 2,7p "$0";;
esac
