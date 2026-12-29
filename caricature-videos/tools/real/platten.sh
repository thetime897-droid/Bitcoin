# lauf.sh ZIEL MODUS FADEN szene… : Szenen nacheinander
Z=$1 M=$2 F=$3; shift 3; for s in "$@"; do a=$SECONDS; REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python /home/user/Bitcoin/caricature-videos/tools/blender/real_kuba.py $Z $s $M --faden $F > log_$s.txt 2>&1; grep -E "Error|line [0-9]+, in|^fertig" log_$s.txt | grep -v CUEW | tail -4; echo "$s $((SECONDS-a)) s"; done
