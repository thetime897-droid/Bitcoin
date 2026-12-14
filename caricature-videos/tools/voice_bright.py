#!/usr/bin/env python3
"""Stimmkette für dumpfe Handy-/Codec-Aufnahmen (Nutzer-Aufnahme Saveback, Dez. 2026).

    python3 tools/voice_bright.py raw.wav voice.wav

1. leichte Entrauschung (Hochpass 75 Hz, afftdn nr 8)
2. `voice_match.py … 14` – Frequenzbild an eine Studio-Sprachkurve angleichen (Höhen fehlten ~25 dB)
3. Boxigkeit raus (−9 dB @400 Hz), etwas Körper (+1,5 dB @140 Hz), Exciter für Luft ab 3,5 kHz,
   −2,5 dB @2,9 kHz gegen Härte, De-Esser, sanfter Kompressor 2,5:1, Tiefpass 15,5 kHz.
Ergebnis liegt im Langzeitspektrum nahe an der Zielkurve (Rauschteppich ~−40 dB).
"""
import subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
CHAIN = ("highpass=f=90,equalizer=f=400:t=o:w=1.6:g=-9,lowshelf=f=140:g=1.5,"
         "aexciter=amount=2.0:drive=6:blend=0:freq=3500:ceil=16000:listen=0,equalizer=f=2900:t=q:w=1.0:g=-2.5,"
         "deesser=i=0.6:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=90:makeup=3,"
         "lowpass=f=15500")


def main(src, dst):
    tmp = Path(tempfile.mkdtemp(prefix="vb_"))
    run = lambda *a: subprocess.run(a, check=True)
    run("ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "48000", "-af", "highpass=f=75,afftdn=nr=8:nf=-44:tn=1",
        str(tmp / "pre.wav"))
    run(sys.executable, str(HERE / "voice_match.py"), str(tmp / "pre.wav"), str(tmp / "m.wav"), "14")
    run("ffmpeg", "-y", "-v", "error", "-i", str(tmp / "m.wav"), "-af", CHAIN, dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
