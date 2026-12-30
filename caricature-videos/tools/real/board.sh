#!/bin/bash
# Storyboard bauen: board.sh PLATTEN NAME KOMPOSITION ANZAHL [SKALA] [hell] → Bilder in /tmp/claude-0/story/NAME/st (Platten aus real_NAME.py, Motive in NAMEBoard.tsx, entry_boards.tsx)
cd "$(dirname "$0")/../.."; W=/tmp/claude-0/story/$2; mkdir -p "$W/st" "remotion/public/$2"; python3 tools/real/boardbild.py "$1" "remotion/public/$2" $6 || exit 1
for o in fox actor quant "$2"; do mkdir -p "$W/pub/$o"; cp -ru "remotion/public/$o/." "$W/pub/$o/"; done; cd remotion; npx remotion bundle src/puppet/entry_boards.tsx --out-dir="$W/b" --public-dir="$W/pub" --log=error >/dev/null || exit 1
node sheet.cjs "$W/b" "$3" "$W/st" "$(python3 -c "print(','.join(str(i*60+45) for i in range($4)))")" "${5:-0.6}" 2>&1 | grep -E "Error" | head -3; ls "$W/st" | wc -l
