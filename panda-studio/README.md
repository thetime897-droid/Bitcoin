# Börsen-News Studio (Blender-Pipeline)

Erzeugt ein 9:16-Kurzvideo (1080×1920, 30 fps) im hellen, cleanen 3D-Look. Grundlage ist die Sprachspur des Testvideos `nvidia_news_studio_TEST.mp4`. Ein Panda kommt nicht vor.

## Ablauf

| Schritt | Datei | Ergebnis |
|---|---|---|
| Bildschirm-Inhalte | `screens.py` | animierte Bildsequenzen für Hauptwand, Chart-Wand und Sitzungssaal-Screen |
| 3D-Welt | `world.py` | Blender-Szene (`build/scene.blend`) mit allen Zonen, Kamera und gebackener Animation |
| Render | `render.py` | Cycles-Frames (`build/frames`), lässt sich fortsetzen |
| Sound | `audio.py` | Original-Stimme + synthetische SFX + Musikbett, Ducking, −14 LUFS / −1 dBTP |
| Compositing | `compose.py` | Karten, Wort-für-Wort-Untertitel, Whip-Blur, Flash, Vignette, Filmkorn |
| Alles | `build.sh` | `out/nvidia_news_studio_v2.mp4` |

Alle Inhalte stehen zentral in `config.json`: Szenen-Zeiten, Untertitel mit Wort-Timing, Karten, Daten und Sound-Cues. Für ein neues Video tauschst du dort Texte, Zeiten und Zahlen.

## Szenen

| Zeit | Zone | Inhalt |
|---|---|---|
| 0,0–1,6 s | GPU-Void | Explodierende Grafikkarte, Kamera taucht in den leuchtenden Chip, Flash-Übergang |
| 1,6–4,0 s | Studio | Zähler +29,72 % auf der Wand, 3D-Pfeil steigt aus dem Podest, grüne Partikel |
| 4,0–6,8 s | Stadt | Geldtürme wachsen straßenweise, Kran-Fahrt nach oben |
| 6,8–9,6 s | Sitzungssaal | Stimm-Lichter gehen nacheinander grün an, Dolly zum Abstimmungs-Screen |
| 9,6–13,8 s | Chart-Wand | Kurs zeichnet sich, −14 %-Marker, Stille, dann Ausbruch +30 % mit Kamera-Shake |
| 13,8–17,5 s | Studio (rot) | Warnschild, Kalenderblatt reißt ab (1. Dez.), Kapitol steigt auf, Dutch Angle |
| 17,5–19,6 s | Studio | Kran-Pull-back, Follow-Karte, Whip zurück zur GPU (nahtloser Loop) |

## Hinweise

- **Platzhalterdaten:** Alle Kurse und Kennzahlen stammen aus dem Testvideo. Ersetze sie vor einer Veröffentlichung durch echte Daten. Danach blendest du das kleine „Demo“-Label mit `meta.demo_label: false` aus.
- **Logo:** Statt eines Firmenlogos zeigt die Karte das Monogramm „NV“.
- **Sounds:** Alle Effekte und die Musik werden in `audio.py` per Code erzeugt und sind daher lizenzfrei.
- **In Blender öffnen:** Du kannst `build/scene.blend` in Blender 5.x öffnen und dort weiterbearbeiten. Die Bildschirm-Sequenzen liegen in `build/seq_*`.
