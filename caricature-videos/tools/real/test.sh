# test.sh PLATTEN zeiten… (Gruppen parallel): Endbild-Stichproben mit Panda und Grafik → st.jpg
cd /home/user/Bitcoin/caricature-videos; N=kubareal; W=/tmp/claude-0/story/$N; Q=remotion/public/$N; Z=$1; shift; rm -rf $W/w $W/st; mkdir -p $W/w $W/st; export REAL=/tmp/claude-0/real
python3 tools/prep_story.py examples/$N.json --ohne-ton >/dev/null
for g in "$@"; do python3 tools/realcomp.py $Z $Q/plan.json tools/regie_kuba.py $W/w --at $g 2>&1 | grep -E "[Ee]rror|line" | tail -3 & done; wait
ls $W/w | wc -l; A=$(IFS=,; echo "$*"); rm -rf $W/b $W/pub; mkdir -p $W/pub/$N; cp -r remotion/public/{fox,actor,quant} $W/pub/; cp $Q/audio.wav $W/pub/$N/; cd remotion; npx remotion bundle src/puppet/entry_$N.tsx --out-dir=$W/b --public-dir=$W/pub --log=error >/dev/null; ln -s $W/w $W/b/public/$N/bg
F=$(python3 -c "print(','.join(str(int(float(x)*30)) for x in '$A'.split(',')))"); node sheet.cjs $W/b KubarealShort $W/st $F ${B:-0.36} 2>&1 | grep -E "^Error" | head -3; ls $W/st | head -40
