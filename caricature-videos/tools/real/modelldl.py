"""CC0-Modelle von Poly Haven holen und prüfen (nur glTF + JPG + BIN, kein ausführbarer Inhalt):  python3 -I tools/real/modelldl.py ZIELORDNER name …"""
import hashlib, io, json, struct, subprocess, sys
from pathlib import Path
from PIL import Image
U = "https://dl.polyhaven.org/file/ph-assets/Models"; Z = Path(sys.argv[1]).resolve()
def hol(u): return subprocess.run(["curl", "-sSf", "-m", "90", u], check=True, capture_output=True).stdout
for m in sys.argv[2:]:
    d = Z / m; (d / "textures").mkdir(parents=True, exist_ok=True); g = hol(f"{U}/gltf/1k/{m}/{m}_1k.gltf"); j = json.loads(g); assert j["asset"]["version"] == "2.0"; (d / f"{m}.gltf").write_bytes(g)
    for b in j["buffers"]:
        assert b["uri"] == Path(b["uri"]).name and b["uri"].endswith(".bin"), b["uri"]; x = hol(f"{U}/gltf/1k/{m}/{b['uri']}"); assert len(x) >= b["byteLength"]; (d / b["uri"]).write_bytes(x); print(m, b["uri"], len(x), hashlib.sha256(x).hexdigest()[:16])
    for i in j.get("images", []):
        n = Path(i["uri"]).name; assert i["uri"] == f"textures/{n}" and n.endswith(".jpg"), i["uri"]; x = hol(f"{U}/jpg/1k/{m}/{n}"); assert x[:3] == b"\xff\xd8\xff"; Image.open(io.BytesIO(x)).load(); (d / "textures" / n).write_bytes(x); print("  ", n, len(x), hashlib.sha256(x).hexdigest()[:16])
