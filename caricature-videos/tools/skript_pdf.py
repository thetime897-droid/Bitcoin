#!/usr/bin/env python3
"""Sprechskript als PDF im Handyformat, große Schrift.
    python3 tools/skript_pdf.py skripte/NAME.md      → skripte/NAME.pdf
Format: "# Titel", eine Unterzeile, dann Absätze; **betont**, [Regiehinweis], "> Zusatz"."""
import html, os, re, subprocess, sys, tempfile
src = sys.argv[1]; out = os.path.splitext(src)[0] + ".pdf"
bl = [b.strip() for b in open(src, encoding="utf-8").read().split("\n\n") if b.strip()]
titel, unter = (bl[0].split("\n") + [""])[:2]
fett = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))
k = "".join(f'<p class="r">{fett(b[1:-1])}</p>' if b[0] == "[" else f'<p class="z">{fett(b[1:].strip())}</p>' if b[0] == ">" else f"<p>{fett(b)}</p>" for b in bl[1:])
doc = f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>{html.escape(titel[2:])}</title><style>
@page{{size:108mm 192mm;margin:9mm 9mm}} body{{margin:0;font:15pt/1.38 'Liberation Sans',Arial,sans-serif;color:#161a23}}
h1{{font-size:20pt;line-height:1.15;margin:0 0 1.5mm}} .u{{font-size:10pt;color:#5b6475;margin:0 0 7mm}}
p{{margin:0 0 4.4mm;break-inside:avoid;orphans:3;widows:3}} .r{{font-size:10.5pt;color:#2457c5;margin:-1mm 0 4mm}}
.z{{font-size:11.5pt;background:#eef2fa;padding:3.5mm 4mm;border-radius:2mm;margin:5mm 0 0}}</style>
<h1>{html.escape(titel[2:])}</h1><p class="u">{html.escape(unter)}</p>{k}</html>"""
with tempfile.TemporaryDirectory() as d:
    h = os.path.join(d, "s.html"); open(h, "w", encoding="utf-8").write(doc)
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(out)}", "file://" + h], check=True, capture_output=True, timeout=60)
print(out)
