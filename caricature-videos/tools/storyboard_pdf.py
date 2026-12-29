#!/usr/bin/env python3
"""Storyboard als PDF im Handyformat: eine Seite je Szene mit echten Bildern aus story.sh check.
    python3 tools/storyboard_pdf.py storyboards/NAME.json BILDERORDNER      → storyboards/NAME.pdf   (bilder = Bildnummern s_XXXX.jpeg)"""
import base64, html, json, os, subprocess, sys, tempfile
src, bil = sys.argv[1:3]; d = json.load(open(src, encoding="utf-8")); out = os.path.splitext(src)[0] + ".pdf"; e = lambda s: html.escape(s, quote=False)
img = lambda n: f'<img src="data:image/jpeg;base64,{base64.b64encode(open(os.path.join(bil, f"s_{n:04d}.jpeg"), "rb").read()).decode()}">'
S = "".join(f'<section><h2>{i}. {e(s["name"])}</h2><p class="t">{e(s["zeit"])}</p><div class="b n{len(s["bilder"])}">{"".join(map(img, s["bilder"]))}</div><p class="x">„{e(s["text"])}“</p><dl><dt>Bild</dt><dd>{e(s["bewegung"])}</dd><dt>Panda</dt><dd>{e(s["panda"])}</dd><dt>Ton</dt><dd>{e(s["ton"])}</dd></dl></section>' for i, s in enumerate(d["szenen"], 1))
doc = f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>{e(d["titel"])}</title><style>
@font-face{{font-family:T;src:url(file://{os.path.abspath("toonfin/fonts/InterDisplay-ExtraBold.otf")})}} @page{{size:108mm 192mm;margin:8mm}} body{{margin:0;font:10.6pt/1.4 'Liberation Sans',Arial,sans-serif;color:#11131a}}
section{{break-after:page}} section:last-child{{break-after:auto}} h1,h2{{font-family:T;line-height:1.1;margin:0}} h1{{font-size:29pt}} h2{{font-size:17pt;padding-top:2mm}} p{{margin:0}} .t{{color:#5b6475;margin:1mm 0 3.5mm}}
.b{{display:flex;gap:2.5mm;justify-content:center}} .b img{{display:block;border-radius:2mm;min-width:0}} .n1 img{{height:79mm}} .n2 img{{width:44.5mm}} .n3 img{{width:29mm}} .x{{font-size:12pt;line-height:1.35;margin:4mm 0 3.5mm}}
dl{{display:grid;grid-template-columns:14mm 1fr;gap:1.6mm 2mm;margin:0}} dt{{font-weight:700;color:#2f6fdb}} dd{{margin:0}} .u{{display:grid;grid-template-columns:repeat({5 if len(d["szenen"]) > 8 else 4},1fr);gap:2mm;margin-top:5mm}} .u img{{width:100%;border-radius:1.5mm;display:block}} .c{{margin:0 0 2.4mm;font-size:9.6pt;line-height:1.32;break-inside:avoid}} .c b{{display:block}} .r{{color:#d3303e}} .g{{color:#15835a}} .o{{color:#b06a00}} .v{{margin-top:6mm;font-size:13pt}} ul{{margin:2mm 0 0;padding-left:5mm}} li{{margin-bottom:1.6mm}} h2+.c{{margin-top:3mm}}</style>
<section><h1>{e(d["titel"])}</h1><p class="t">{e(d["unter"])}<br>{e(d["fuss"])}</p><div class="u">{"".join(img(s["bilder"][-1]) for s in d["szenen"])}</div><h2 class="v">Neu gegenüber dem letzten Video</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in d["besser"])}</ul></section>{S}
<section><h2>Faktencheck</h2>{"".join(f'<p class="c"><b class="{"r" if a.startswith("Muss") else "o" if a.startswith("Bitte") else "g"}">{e(a)}</b>{e(b)}</p>' for a, b in d["check"])}</section></html>"""
with tempfile.TemporaryDirectory() as t:
    h = os.path.join(t, "s.html"); open(h, "w", encoding="utf-8").write(doc)
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(out)}", "file://" + h], check=True, capture_output=True)
print(out)
