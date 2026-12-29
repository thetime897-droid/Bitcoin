# komp.sh PLATTEN PLAN PARALLEL a:b … → Bilder nach bg, neue Bereiche starten, sobald ein Platz frei ist
cd /home/user/Bitcoin/caricature-videos; export REAL=/tmp/claude-0/real OMP_NUM_THREADS=1; Z=$1; P=$2; N=$3; shift 3
printf '%s\n' "$@" | xargs -P $N -I{} python3 -c "
import subprocess,sys; r=subprocess.run([sys.executable,'tools/realcomp.py','$Z','$P','tools/regie_tank.py','remotion/public/tanken/bg','--frames','{}'],capture_output=True,text=True); print('{}',r.returncode,r.stderr[-300:] if r.returncode else '',flush=True)"
echo KOMPFERTIG
