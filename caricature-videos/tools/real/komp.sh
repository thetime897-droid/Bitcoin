# NAME=schnee komp.sh PLATTEN PLAN PARALLEL a:b … → Bilder nach remotion/public/NAME/bg, neue Bereiche starten, sobald ein Platz frei ist
cd "$(dirname "$0")/../.."; NAME=${NAME:-tanken}; export REAL=/tmp/claude-0/real OMP_NUM_THREADS=1; Z=$1; P=$2; N=$3; shift 3
printf '%s\n' "$@" | xargs -P $N -I{} python3 -c "
import subprocess,sys; r=subprocess.run([sys.executable,'tools/realcomp.py','$Z','$P','tools/regie_$NAME.py','remotion/public/$NAME/bg','--frames','{}'],capture_output=True,text=True); print('{}',r.returncode,r.stderr[-300:] if r.returncode else '',flush=True)"
echo KOMPFERTIG
