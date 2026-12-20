"""Blender-Renders fürs Repo verkleinern: Dreh-Sequenzen → WebP mit Alpha, Räume → JPG.

    python3 tools/blender/pack.py RENDER_DIR   (enthält card/, coin/, room_*.png)  → assets/fox3d/
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
src = Path(sys.argv[1])
dst = ROOT / "assets" / "fox3d"
for seq in ("card", "coin"):
    if (src / seq).exists():
        (dst / seq).mkdir(parents=True, exist_ok=True)
        for f in sorted((src / seq).glob("*.png")):
            im = Image.open(f).convert("RGBA")
            im.save(dst / seq / (f.stem + ".webp"), "WEBP", quality=88, method=6)
(dst / "rooms").mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("room_*.png")):
    Image.open(f).convert("RGB").save(dst / "rooms" / (f.stem[5:] + ".jpg"), "JPEG", quality=90, optimize=True)
print(sum(p.stat().st_size for p in dst.rglob("*") if p.is_file()) // 1024, "KB in", dst)
