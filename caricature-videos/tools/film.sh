#!/bin/bash
# Film auf weißer Bühne:  tools/film.sh NAME probe sek,sek,… [breite]  → Prüfbogen mit Panda und Schrift (nimmt fertige Bilder, sonst die nächsten vorhandenen)
#                         tools/film.sh NAME video ZIEL.mp4            → Hintergrund zusammensetzen, Endvideo, Messwerte
#                         tools/film.sh NAME stelle ZIEL.mp4 VON BIS   → nach „video“: nur Schrift/Panda geändert, also nur diese Bilder neu rechnen und einsetzen
#                         tools/film.sh NAME schrift ZIEL.mp4          → wie „video“, aber mit den vorhandenen Hintergründen (nur Schrift oder Panda geändert)
#                         tools/film.sh NAME clip ZIEL.mp4 BILDER       → nur die ersten BILDER als Vorschau mit Ton (Einstieg zeigen, bevor der ganze Film gerechnet ist)
set -e
N=$1 X=$2 A=$3; P=$(cd "$(dirname "$0")/.." && pwd); R=$P/remotion; W=/tmp/claude-0/story/$N; Q=$R/public/$N; mkdir -p "$W"; cd "$P"; CH=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | head -1)
bundle() { rm -rf "$W/b" "$W/pub"; mkdir -p "$W/pub/$N"; cp -r "$R"/public/{fox,actor,quant} "$W/pub/"; cp "$Q/audio.wav" "$W/pub/$N/"; (cd "$R"; npx remotion bundle src/puppet/entry_$N.tsx --out-dir="$W/b" --public-dir="$W/pub" --log=error >/dev/null); ln -s "$1" "$W/b/public/$N/bg"; }
B_=$(python3 -c "import json;print(json.load(open('$Q/plan.json'))['fps'])"); [ "$B_" -gt 30 ] && RATE="-maxrate 11000k -bufsize 22000k" || RATE="-maxrate 6500k -bufsize 13000k"      # Bilder je Sekunde
case $X in
probe) rm -rf "$W/w" "$W/st"; mkdir -p "$W/w" "$W/st"; python3 tools/film_komp.py $N --ziel "$W/w" --at "$A" & bundle "$W/w"; wait; python3 tools/film_komp.py $N --ziel "$W/w" --liste
  F=$(python3 -c "print(','.join(str(int(float(x)*$B_)) for x in '$A'.split(',')))"); (cd "$R"; node sheet.cjs "$W/b" "$N" "$W/st" "$F" "$(python3 -c "print(${4:-300}/1080)")" 2>&1 | grep -v -i memory || true); python3 tools/story_sheet.py "$W/st" ${5:-8}; ls "$W"/st/sheet*.png;;
video|schrift) F=$(python3 -c "import json;print(json.load(open('$Q/plan.json'))['frames'])"); if [ $X = video ]; then rm -rf "$Q/bg"; mkdir -p "$Q/bg"; for k in 0 1 2 3; do python3 tools/film_komp.py $N --teil $k/4 & done; wait; python3 tools/film_komp.py $N --liste; fi; [ "$(ls "$Q"/bg/f_*.jpg | wc -l)" = "$F" ] || { echo "Bilder fehlen"; exit 1; }
  bundle "$Q/bg"; H=$((F/2)); cd "$R"; for h in "a 0 $((H-1))" "b $H $((F-1))"; do set -- $h; npx remotion render "$W/b" "$N" "$W/$1.mp4" --frames=$2-$3 --muted --browser-executable="$CH" --concurrency=2 --crf=15 --log=error & done; wait; cd "$P"; printf "file $W/a.mp4\nfile $W/b.mp4\n" > "$W/l.txt"
  ffmpeg -y -v error -f concat -safe 0 -i "$W/l.txt" -i "$Q/audio.wav" -map 0:v -map 1:a -r $B_ -c:v libx264 -preset medium -crf 18 $RATE -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$A"
  echo "Bilder: $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$A") von $F, $(du -h "$A" | cut -f1)"; ffmpeg -hide_banner -nostats -i "$A" -af ebur128=peak=true:framelog=quiet -vf "scale=270:-2,blackdetect=d=0.05,freezedetect=n=-55dB:d=0.4" -f null - 2>&1 | grep -E "I:|Peak:|black_|freeze_" || true;;
clip) B=$4; AT=$(python3 -c "print(','.join(f'{f/$B_+.001:.4f}' for f in range($B)))"); rm -rf "$W/c"; mkdir -p "$W/c"; L=(); for k in 0 1 2 3; do python3 tools/film_komp.py $N --ziel "$W/c" --at "$AT" --teil $k/4 & L+=($!); done; for p in "${L[@]}"; do wait $p; done; python3 tools/film_komp.py $N --ziel "$W/c" --liste
  bundle "$W/c"; (cd "$R"; npx remotion render "$W/b" "$N" "$W/c.mp4" --frames=0-$((B-1)) --muted --browser-executable="$CH" --concurrency=4 --crf=15 --log=error)
  ffmpeg -y -v error -i "$W/c.mp4" -i "$Q/audio.wav" -t $(python3 -c "print($B/$B_)") -map 0:v -map 1:a -r $B_ -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$A"
  echo "Bilder: $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$A") von $B";;
stelle) F=$(python3 -c "import json;print(json.load(open('$Q/plan.json'))['frames'])"); bundle "$Q/bg"; (cd "$R"; npx remotion render "$W/b" "$N" "$W/p.mp4" --frames=$4-$5 --muted --browser-executable="$CH" --concurrency=2 --crf=15 --log=error)
  ffmpeg -y -v error -f concat -safe 0 -i "$W/l.txt" -i "$W/p.mp4" -i "$Q/audio.wav" -filter_complex "[1:v]setpts=PTS-STARTPTS+$4/$B_/TB,scale=out_range=tv,format=yuv420p[p];[0:v]scale=out_range=tv,format=yuv420p[g];[g][p]overlay=eof_action=pass:format=yuv420[v]" -map "[v]" -map 2:a -r $B_ -c:v libx264 -preset medium -crf 18 $RATE -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$A"
  echo "Bilder: $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$A") von $F";;
esac
