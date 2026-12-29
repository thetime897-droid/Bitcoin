#!/usr/bin/env python3
"""Sprechskript als PDF im Handyformat, große Schrift.
    python3 tools/skript_pdf.py skripte/NAME.md      → skripte/NAME.pdf
Format: "# Titel", eine Unterzeile, dann Absätze; **betont**, [Regiehinweis], "> Zusatz"."""
import html, os, re, subprocess, sys, tempfile
src = sys.argv[1]; out = os.path.splitext(src)[0] + ".pdf"
bl = [b.strip() for b in open(src, encoding="utf-8").read().split("\n\n") if b.strip()]
titel, unter = (bl[0].split("\n") + [""])[:2]
fett = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))
def absatz(b):
    """Zusätzlich für längere Texte: "## Zwischentitel", Listen (- oder 1.), Tabellen (| a | b |)"""
    aus, art = [], None
    for z in b.split("\n"):
        neu = "h" if z.startswith("## ") else "ul" if z.startswith("- ") else "ol" if re.match(r"\d+\. ", z) else "table" if z.startswith("|") else "p"
        if neu != art or neu == "h": aus.append((neu, [])); art = neu
        aus[-1][1].append(z)
    t = lambda s: re.sub(r"`(.+?)`", r"\1", fett(s)); h = ""
    for a, L in aus:
        if a == "h": h += f"<h2>{t(L[0][3:])}</h2>"
        elif a == "p": h += f"<p>{t(' '.join(L))}</p>"
        elif a == "table": h += "<dl>" + "".join(f"<dt>{t(c[1].strip())}</dt><dd>{t(c[2].strip())}</dd>" for c in (z.split("|") for z in L[2:])) + "</dl>"
        else: h += f"<{a}>" + "".join(f"<li>{t(re.sub(r'^(- |[0-9]+[.] )', '', z))}</li>" for z in L) + f"</{a}>"
    return h
lang = any(b.startswith("## ") for b in bl)
k = "".join(f'<p class="r">{fett(b[1:-1])}</p>' if b[0] == "[" else f'<p class="z">{fett(b[1:].strip())}</p>' if b[0] == ">" else absatz(b) if lang else f"<p>{fett(b)}</p>" for b in bl[1:])
doc = f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>{html.escape(titel[2:])}</title><style>
@page{{size:108mm 192mm;margin:9mm 9mm}} body{{margin:0;font:15pt/1.38 'Liberation Sans',Arial,sans-serif;color:#161a23}}
h1{{font-size:20pt;line-height:1.15;margin:0 0 1.5mm}} .u{{font-size:10pt;color:#5b6475;margin:0 0 7mm}}
p{{margin:0 0 4.4mm;break-inside:avoid;orphans:3;widows:3}} .r{{font-size:10.5pt;color:#2457c5;margin:-1mm 0 4mm}}
.z{{font-size:11.5pt;background:#eef2fa;padding:3.5mm 4mm;border-radius:2mm;margin:5mm 0 0}}{"body{font-size:11pt} h2{font-size:14pt;line-height:1.2;margin:6mm 0 2mm;break-after:avoid} p{margin:0 0 3mm} ul,ol{margin:0 0 3mm;padding-left:5.5mm} li{margin-bottom:1.5mm;break-inside:avoid} dl{margin:0 0 3mm} dt{font-weight:700;color:#2457c5} dd{margin:0 0 1.8mm}" if lang else ""}</style>
<h1>{html.escape(titel[2:])}</h1><p class="u">{html.escape(unter)}</p>{k}</html>"""
with tempfile.TemporaryDirectory() as d:
    h = os.path.join(d, "s.html"); open(h, "w", encoding="utf-8").write(doc)
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(out)}", "file://" + h], check=True, capture_output=True, timeout=60)
print(out)
