# Panda_investiert Video-Vorlage (vom Nutzer abgenommen – so beibehalten!)

> **AKTUELLER STIL (Nutzer, 22.12.2026: „genau so weitermachen“): der Story-Stil** – Türkei-Skandal, KI-Geldkreislauf. Für jedes neue Video gilt
> der Abschnitt „So bleibt es“ im Kapitel „Story-Stil“ weiter unten. Ältere Kapitel nur als Archiv lesen.
> **Vor jedem Video `LERNTAGEBUCH.md` lesen**, daraus 1–2 Punkte verbessern und das Ergebnis dort eintragen (Nutzer, 23.12.2026: Aufmachung und Schnitt
> behalten, aber stetig besser werden: flüssiger, Panda echter, Gebäude realistischer, Sounds besser). Rückmeldungen zu Videos sofort dort eintragen.

Referenz: `demo/sap_panda_news_FINAL.mp4`, Plan `examples/sap_panda_news.plan.json`,
Engine `toonfin/pandanews.py` + Illustrationen `toonfin/illus.py`.
Render: `python -m toonfin render <plan.json> --out out/<name>.mp4` (60 fps, 1080×1920).

## Ton & Text
- **Immer Originalton und Original-Untertitel aus dem Video des Nutzers.** Untertitel-Wortlaut aus den
  eingebrannten Untertiteln ablesen (Frames croppen), offensichtliche Transkriptionsfehler korrigieren.
- Keine eigene Musik, wenn das Original schon Musik hat.

- **Stimme (abgenommen):** Klang an das SAP-Video angleichen: `tools/voice_match.py in.wav out.wav 6 sap_ref.wav`
  (Referenz = Ton aus dem SAP-Original, warm/dunkel), danach `highpass 75, afftdn nr 6, agate, deesser 0,4,
  Kompressor 2,6:1`. Ohne Referenz: `tools/voice_match.py in.wav out.wav 8` (gleicht das Frequenzbild an eine
  Studio-Sprachkurve an – dumpfe/boxige Handy-/Laptop-Aufnahmen: Tiefmitten bis -12 dB, Präsenz/Luft bis +8 dB),
  dann leicht: `highpass=80, afftdn=nr=6, agate (range 0.25), deesser, Kompressor 1,7:1`.
  **Update (Nutzer: „zu dumpf“):** nach dem SAP-Match heller statt wärmer:
  `highpass 80, afftdn nr 6, agate, EQ -2 dB @300 Hz, +4,5 dB @3 kHz (Q 1,4), treble +3,5 dB @8 kHz, deesser 0,55,
  Kompressor 2,6:1` (Präsenz 2–5 kHz ~3,5 dB über der alten Version). Ersetzt den „wärmer“-Schritt unten.
  Neuer Ton auf fertiges Video: `tools/remix_audio.py plan.json video.mp4 out.mp4 voice.wav` (Bild bleibt).
  **Nie mehrfach komprimieren/limiten.** Mastering linear, `master_lufs: -16.8` (abgenommen: Stimme nicht zu laut). Nach dem Match-EQ leicht
  wärmer: `lowshelf +1,2 dB @150 Hz`, `-1,2 dB @3,6 kHz`, De-Esser 0,6.
- Effekte: jeder Sound wird auf seinen lautesten Moment eingepegelt (gleich laut wirkend), `SFX_TRIM` setzt
  Riser (0.6), Kasse, Schimmer tiefer.

## Look
- **Hintergrund immer weiß.** Farbe nur in Grafiken/Animationen (Akzentstreifen, Funken, Pillen).
- Jede Seite kommt gefüllt rein und schiebt die alte weg (seitlich, abwechselnd links/rechts,
  Bewegungsunschärfe). Elemente gleiten weich ein (`at`) und fliegen nach links raus (`until`).
- **Bild nie leer, nie überladen:** pro Seite eine große Illustration (`illus`) ODER ein
  professioneller Chart/Karte, plus Headline oben. Grafiken in guter Größe (~650–700 px breit).
- **Nichts darf in die Headline laufen** (Illustrationen werden unter y=400 abgeschnitten) und
  nichts in andere Grafiken (z. B. Haken neben den Chart, nicht hinein).
- Mischung aus **richtig professionell** (Kerzen-Charts `candles`, Balken `bars` in **einheitlicher
  Farbe**, KPI-Karten mit Zähler, Spannen, Laufband `tape`, Info-Karten `info`) und **coolen
  Illustrationen mit Motion Graphics** (Geldberg wächst + Pokal, Grabstein bricht auf, Geld-Regen in
  Eimer, Stapel wächst, Tacho-Zeiger, Kalender wird eingekreist, Rakete …).
- Themenbezogene Illustrationen nutzen bzw. ergänzen: Autos `car`, Raketen `rocket`, Panzer/Rüstung
  `tank`, News `newspaper` / `phone`, Rekord `trophy`, Warnung `warning`, Analyse `magnifier`,
  Prognose `gauge`, Termin `calendar`, Problem `hook`, Totgesagt `tombstone`, Wachstum `stack`/`cloud`.
  Fehlt ein Motiv, eine neue Funktion in `toonfin/illus.py` im gleichen Stil anlegen.
- Keine echten Firmenlogos (Ausnahme seit Nutzerwunsch „wie echt“: im hellen Analyse-Studio das Logo der besprochenen Aktie aus `toonfin/logos/` (simple-icons), redaktionelle Nutzung).
- Kerzen-Charts sind simuliert, solange keine echten Kursdaten verfügbar sind – im Chat so benennen.

## Short-Layout (neu, Nutzerwunsch: rechte TikTok-Spalte freihalten)
- Rechts (x > ~935) liegen bei TikTok Like/Kommentar/Teilen → dort nichts Wichtiges. Inhalte mittig: Mitte x=545,
  Breite ≤ 750 (165–925), y 400–1130. Panda tiefer unten links (`panda_pos` x=175, y=1665, h=540).
  Untertitel darüber mittig-rechts: `layout` cap_x=625, cap_w=600, cap_y=1232, cap_size=66, `cap_chars: 15`;
  `stage` = [150, 395, 935, 1135]. Pillen höchstens bis y=1040. Vorlage: `examples/nu_brasilien_short.plan.json`.

## Panda
- Nur die sauberen HQ-Posen aus `toonfin/panda/` (Real-ESRGAN, `tools/esrgan_np.py`). Keine runden
  Panda-Einblendungen, immer genau ein Panda, fest auf seiner Position (`panda_pos`), keine
  Mundbewegung. Posenwechsel per Squash + kleinem Hüpfer, Pose passend zur Aussage.

## Sound (ausgewogen, kein „Sound-Engineering“)
- Ein einheitlicher Whoosh bei Seitenwechsel und großen Einflügen, Pop bei Zahlen/Plaketten,
  Registrierkasse bei Geldbeträgen, Einzel-Akzente nur wo es passt (Riss, Schimmer, Glocke, Riser im
  Hook). Mindestabstände in `MIN_GAP`. Kein Klicken, Ticken, dumpfes Bumm.
- Eigene Sounds (z. B. Pixabay) in `toonfin/sfx/custom/` ersetzen die eingebauten.

## Einstieg
- Erste Sekunden sofort packend: `breaking`-Motion-Graphic (rote/schwarze Bänder, Titel, Warnlichter),
  dann fliegt der Chart rein und zeichnet sich live; Laufband oben, Riser zur Enthüllung.
- Gestapelte Illustrationen (z. B. `stack`) so niedrig halten, dass sie nie in die Headline wachsen.

## Starker Einstieg + Panda redet mit dem Zuschauer (Nutzerwunsch, 25.12.2026)
- **Einstieg = ein großes Motiv ganz nah** (füllt in Bild 0 das Format), das in den ersten 0,2 s etwas tut (Augen gehen auf, etwas schaltet
  sich ein), dann ab etwa 0,45 s eine schnelle, weiche Rückfahrt, die zeigt, wo wir sind; bis etwa 1,2 s steht der Panda im Bild und reagiert.
  Ohne Ton verständlich, Titel höchstens zwei Wörter. Nie mit Totale oder leerem Himmel beginnen. Schon im Storyboard drei Bilder nur für die erste Sekunde zeigen.
- **Rückfahrt nie durch den Panda:** Er steht während der Fahrt seitlich außerhalb (`panda=[-4.4, 1.6]`) und läuft danach per `vor` ins Bild.
  Den Anfang immer Bild für Bild aus dem fertigen Video ansehen: Standbilder im Abstand von 0,2 s haben den Fehler (0,83 s) übersehen.
- **Panda kommt nach vorn:** `"vor": [["ereignis-0.35", Dauer, x, y], …]` an der Station (echter Weg im 3D-Raum, y um −2,3 bis −2,9 = Brustbild).
  Zwei- bis viermal je Video, an Sätzen, die den Zuschauer meinen; mindestens am Anfang und bei der Schlussfrage. Gleiche Zeiten in `VOR` der
  `…Acts.tsx` (Schritte). Das Kinn bleibt automatisch über dem Untertitel.
- **Echte Schritte zum Zuschauer (Nutzerwunsch, 25.12.2026):** ab und zu, nicht in jeder Szene; vor allem, wenn der Panda oder ein Hintergrund lange zu sehen ist.
  `nah: [{a, b, n}]` im Programm (Schritte, Hüfte, Gegenarm; gleiche Zeiten wie `vor`), etwa 0,35 s je Schritt, ein langer Gang von etwa 1,7 s je Video.
  Beim Gehen **ganze Figur im Bild** (Maßstab bis etwa 0,88, Schuhe bleiben automatisch über y = 1850), dabei Blick in die Kamera und eine redende Hand. Brustbild nur zum Flüstern und bei der Schlussfrage.
- **Überleiten mit dem Panda:** `"mit": True` an der neuen Station: Der Panda bleibt vorn stehen, nur die Welt hinter ihm wechselt (die Station nicht in `resets` aufnehmen).
- **Hand an beweglichen Dingen (Hebel, Kurbel …):** Griff als `anker` mit `um, laenge, winkel, dreh` (gleiche Werte wie in `worldsX.py`), Arm in `props` per `ik` jedes Bild dorthin rechnen (Vorlage `superActs.tsx`).
  Hand und Gegenstand nie getrennt animieren. Gezogenes darf nicht hinter dem Kopf verschwinden.
- **Blickkontakt:** `kontakt: [[a, b], …]` hält die Augen in der Kamera, `zwinker: [t]` zwinkert; Gesten zum Zuschauer: flüstern, an die Scheibe klopfen, Daumen.
- **Cleaner:** `@room(…, dunst=0.1–0.4)` macht den Hintergrund blasser, damit Panda und Hauptmotiv vorn stehen; Schrift/Ziffern in der Welt dürfen dabei nicht verblassen.
- **Referenz „finanzlehre“** (drei vom Nutzer hochgeladene Videos): Figur wechselt zwischen klein (ganz) und groß (Brustbild), ein Hauptmotiv pro Bild,
  ruhiger blasser Hintergrund, Objekt zerlegt oder verwandelt sich in den ersten zwei Sekunden. Als Prinzip nutzen, nichts kopieren.

## Storyboard zuerst (Nutzerwunsch 24.12.2026)
- Wenn der Nutzer ein Storyboard möchte: Ton 1:1 ausschneiden und lückenlos machen (`tools/pausen.py`), mitschreiben, Fakten im Netz prüfen, Orte bauen, Standbilder mit `story.sh … check`,
  dann `python3 tools/storyboard_pdf.py storyboards/JJJJ-MM-TT_thema.json BILDERORDNER` → PDF senden. **Das Endvideo erst rendern, wenn der Nutzer zusagt.**
- Aufbau: Übersicht, je Szene eine Seite (echte Bilder, Zeit, gesprochener Text, was passiert, Panda, Ton), Faktencheck am Ende.
- Behauptet die Aufnahme mehr als die Quelle: im Bild klarstellen (Fragezeichen im Titel, kleine Quellenzeile) und dem Nutzer sagen.
- Ist im hochgeladenen Bildschirmvideo das Depot zu sehen: nur den Ton verwenden, nie Werte zeigen oder nennen.

## Longform 16:9 (1920×1080)
- Aus dem fertigen Short-Plan erzeugen: `python3 tools/to_longform.py short.plan.json long.plan.json`,
  dann rendern. Referenz: `demo/sap_panda_news_LONGFORM.mp4`.
- Panda groß links (`panda_pos` x=330, y=1050, h=700), Inhaltsbereich rechts (Mitte x≈1270,
  y≈340–950), Headline mittig über dem Inhalt (y≈138), Untertitel einzeilig bei y≈1018.
- Charts/Karten breit (Kerzen 1180 px, Balken/Linien 1000 px), Illustrationen ~0,93×; gleichzeitig
  sichtbare Elemente nebeneinander statt untereinander. Nichts überlappt, nichts am Rand abgeschnitten,
  nichts läuft in Headline oder Untertitel (hohe Motive wie `cloud` kleiner skalieren).

## Transkription ohne eingebrannte Untertitel
- Whisper „small“ (CTranslate2/int8) liegt auf npm in 4 Teilen: `@skillninja/shortmovie-telop-model-p0…p3`
  (MIT). Teile zusammenfügen (`model.bin.part0-3` → `model.bin`, SHA256 in `model.sha256`), dann
  faster-whisper mit `language="de"`, `word_timestamps=True`; Audio vorher selbst dekodieren (numpy, 16 kHz).
  Erkennungsfehler (Fachbegriffe, Zahlen) von Hand korrigieren.

## Zooms & Effekt-Lautstärke
- `zooms: [{at, hold, scale, x, y}]` im Plan: Punch-in nur auf die Grafik, automatisch so begrenzt, dass der
  vergrößerte Inhalt in der freien Bühne bleibt (`stage` = [455, 400, 1066, 1465]: nie in Panda, Headline, Untertitel) (Headline, Panda, Untertitel bleiben
  ruhig), mit Whoosh rein und raus. Für wichtige Stellen, Skala 1,18–1,3.
- `sfx_rel: 0.665` (aktuell abgenommen) = Effekte ~33 % unter der Stimme; 0.75 = 25 % darunter (relativ zur Stimm-Lautheit, `gain` trimmt nur nach unten).

## Musik
- Musik nur auf ausdrücklichen Wunsch (Freistellungsauftrag: Nutzer fand die leise Musik unangenehm → entfernt). `music_bed: {file, rel_db: -17, duck_db: -5}` im Plan: Musik 17 dB unter der Stimme, beim Sprechen weitere 5 dB
  abgesenkt, 0,6 s Fade-in, 2 s Fade-out (kürzere Tracks werden geloopt). Musikdateien nicht ins Repo legen.

## Einblendungen (Overlays) für Facecam-Videos
- `toonfin/inserts.py` + Spec-JSON (Beispiel `examples/european_lithium_inserts.json`). Grafiken im oberen
  Bereich (y ≈ 300–1250), damit TikTok-Buttons, Beschreibung und das Gesicht frei bleiben; feste Bauchbinde
  oben bei y≈205.
- Export immer als `_key.mp4` mit **Magenta-Key** (nicht grün: der Key würde die grünen Grafiken ausstanzen)
  plus `_alpha.webm` mit echter Transparenz. Harte Sticker-Schatten statt weicher, damit der Key sauber bleibt.
- Mit Panda: Karte rechts (x=715, w=610), Panda links (x=185, h=520), keine Überlappung.

## Studio-Stil (3D-Kulissen, sprechender Panda) – Nutzerwunsch nach Referenzvideos
- Engine `toonfin/studio.py` + Software-3D `toonfin/scene3d.py` (Sets: hq, avenue, boardroom, office, studio;
  Kamera fährt pro Shot von `from` nach `to`). Shots ~1–2,5 s, Übergänge `zoom`/`whip`/`cut` mit Whoosh-Varianten.
- Panda in wechselnden Einstellungen (`wide`, `medium`, `close`, `*_left/_right`), **hier mit sprechendem Mund**
  (nur in diesem Stil gewünscht): `toonfin/pandaface.py` malt den gezeichneten Mund jeder Pose weg (Inpainting) und
  zeichnet einen einheitlichen Mund in 5 Öffnungen (gehalten auf 4 Frames, kein Flackern, nie doppelt). Nur Posen in
  `studio.TALK` sprechen (sauber geprüft); `arme_verschraenkt`, `nachdenklich`, `tipp_geben`, `wuetend`,
  `augenzwinkern`, `winken`, `laptop` nicht zum Sprechen verwenden (Reste/Schmierer).
- Zonen (nichts überlappt): Karten y 110–780, kleine Untertitel als Phrase in dunkler Pille bei y≈862 (40 px),
  Panda-Kopf immer unter y≈930. Schilder der 3D-Kulisse per Kamera-Blickrichtung aus der Untertitelzeile halten,
  Panda seitlich stellen, wenn ein Schild in der Mitte steht.
- Kulissen mit Details: `reichstag` (Kuppel, Säulen, Inschrift, Flaggen, Bäume, Laternen), `ministry` (Fensterraster,
  Portal, Schild), `trading` (Monitore mit Krypto-Charts), `avenue` (Bäume, Laternen, Plakat-Text als `set_args`),
  `boardroom` (Screen-Text als `set_args`). Gebäude/Bäume werfen Bodenschatten passend zum Licht.
- Kartentypen zusätzlich: `coins`, `strike`, `reasons`, `vote`, `rule`, `calc`, `warn`.
  Beispiel mit eigener Stimme: `examples/krypto_steuer_studio_spec.py`.
- Glas-Karten mit Farbschimmer drehen sich in 3D rein (`title`, `person`, `news`, `chart`, `kpi`, `quote`, `shrink`,
  `stamp`, `icon`). Kopfzeile „PANDA_INVESTIERT · BÖRSENNEWS datum“, Untertitel Wort für Wort gelb.
- Beispiel: `examples/nvidia_huang_studio_spec.py` → JSON, `python -m toonfin.studio spec.json out.mp4`.

## Vice-City-Stil (GTA-6-artige 3D-Stadt) – Nutzerwunsch
- Set `vicecity` in `toonfin/scene3d.py`: Sonnenuntergangs-Himmel (Verlauf am Horizont), Meer + Strand + Promenade,
  Ocean Drive, Art-déco-Hotels in Pastell mit leuchtenden Neonkanten/Neonschildern (Glow-Pass), Palmen,
  Börsenturm mit LED-Chartwand (x=12.9, y 30–54, z 72–90), Skyline im Dunst, Sportwagen. Warmes Licht/kühle Schatten.
- Eine durchgehende Kamerafahrt `campath` (Keyframes t/pos/target/fov, Hermite mit begrenzten Tangenten – kein
  Durchfliegen von Wänden), leichtes Handkamera-Wackeln `shake`, Bewegungsunschärfe aus der Kamerageschwindigkeit;
  Innenräume per Zoom-Schnitt (`trans: zoom`). Flüge immer erst nach dem Halte-Keyframe starten.
- Panda steht **in der Welt** (`panda.world = [x, z, höhe_m]`, ~2,4 m, Kamera ~6–8 m entfernt), mit Bodenschatten;
  natürliche Bewegung über `body_motion` (Gewichtsverlagerung, Atmen, Nicken beim Sprechen, Füße bleiben stehen).
  Kleidung/Posen unverändert aus `toonfin/panda/`.
- Callout-Karten mit `anchor: [x, y, z]` ziehen eine Linie zu einem Punkt in der 3D-Welt (Aufschlüsselung wie Referenz).
- Whooshs: eigene synthetische Luft-Whooshs `air`, `air_long`, `air_short` (frei, kommerziell nutzbar), an
  Kamera-Keyframes per `whoosh` + `whoosh_at`; Karten kommen mit `air_short` + leisem Pop. Mixkit/Pixabay sind im
  Netzwerk gesperrt (Freigabe vom Nutzer abgelehnt) → eigene Sounds in `toonfin/sfx/custom/` legen, wenn gewünscht.
- Beispiel: `examples/nvidia_comeback_vicecity_spec.py`.

## Helles Studio (aktueller Favorit-Kandidat, Nutzerwunsch nach Referenz „finanzlehre“)
- **Hell, kein Neon.** Set `brightstudio`: weißer, luftiger Raum im Linien-Look (feine graue Kanten, Bodenfliesen,
  Deckenfelder), drei Zonen, durch die die Kamera fließend fliegt (`campath`): A Saal mit großer Leinwand
  (`SCREEN_A`-Ecken) + Stuhlreihen (x=0), B Boardroom (x=+45), C Platinen-/Chip-Wand (x=−45).
- **Einblendungen „wie echt“:** Schlagzeilen ohne Kasten in Bebas Neue (grün/rot/gold) mit grauer Unterzeile
  (`headline`), echte 3D-Icons Microsoft Fluent Emoji 3D (`emoji`, MIT, `toonfin/emoji3d/`), Firmenlogo (`logo`),
  Kurs-Chart-Karte im Referenzstil (`stockchart`). Inhalte können **auf der 3D-Leinwand** liegen (`screen: [4 Ecken]`)
  und bewegen sich dann mit der Kamera.
- **Panda verschwindet bei wichtigen Infos** (`exit_at`, `exit_dir`) und kommt wieder (`enter_at`, `enter_dir`).
- Untertitel: einzelnes gesprochenes Wort, gelb mit dunkler Kontur, direkt über dem Panda-Kopf (`cap_style: word`);
  ohne Panda bei `cap_y`. Kopfzeile hell wie Referenz (`header_style: bar`).
- Beispiel: `examples/nvidia_bright_studio_spec.py`.

## Farbiges Studio v2 (Nutzer-Feedback: Kopfzeile weg, farbenfroh, schneller, nichts überlappt, stärkere Clips)
- **Keine Kopfzeile** (`header_style: none`). ~10 Szenenwechsel in 20 s: Kamerafahrten zwischen den Zonen,
  Farb-Wischer `trans: wipe` (diagonale Bänder Gold/Pink/Blau/Grün, darunter springt die Kamera), Panda raus/rein.
- **Farbe:** eigene Palette `POP` (Grün, Korall-Rot, Gold, Himmelblau, Violett, Pink, Pfirsich, Mint);
  pro Szene farbige Licht-Stimmung `wash: [farbe1, farbe2, stärke]` über dem hellen Set.
- **Clips:** `bigstat` (Farbverlauf-Badge, rollende Zahl, Einrast-Pop, Konfetti, Unter-Chip), `marker`
  (Bebas-Schlagzeile auf farbigem Marker-Balken), `emoji2` (3D-Icon auf Farbscheibe mit Strahlen), `chartclip`
  (Karte mit farbigem Kopf, Logo, leuchtender Linie, Puls-Punkt).
- **Nichts überlappt:** Infos oben (y ~250–1020), Panda-Kopf nie über `min_head` (900); wenn Panda aus dem Bild,
  Untertitel bei `cap_y` (1360). Logo nie hinter dem Panda platzieren.
- Beispiel: `examples/nvidia_color_studio_spec.py` → `demo/nvidia_color_studio_TEST.mp4`.

## News-Studio v3 (aktuell, Nutzer-Feedback: keine Farbschatten, clean, echte Börsen-News-Grafiken, offene 3D-Welt)
- **Keine `wash`-Farbschimmer.** Raum clean hell, Farbe nur als Akzent im Set: schwarze Stühle, schwarze
  Leinwandrahmen.
- **News-Grafiken** (`NEWS` in studio.py): `breaking` (roter Tag + Schlagzeile + Unterzeile, Text-Reveal),
  `ticker` (Logo, Name, Börse, %-Zähler mit Pfeil, Zusatzzeilen), `pricechart` (Achsen, Preis-Labels, Volumen,
  gestrichelte Ereignis-Marker, Last-Price-Tag; als 3D-Leinwand-Inhalt via `screen`), `mcap` (Vergleichsbalken +
  Delta-Pill), `vote` (Abstimmung mit Fortschritt + Haken), `dateblock` (Kalenderblatt + Titel + 3D-Icon).
  Kursverläufe sind Beispieldaten und so beschriftet.
- **Offene 3D-Welt mit Animationen** (`props` pro Shot, pro Frame gebaut): `money` (Geldbündel stapeln sich),
  `gpu` (Grafikkarte zerlegt sich als Explosionszeichnung). Zone D: Straße hinter der Halle (Kran-Fahrt über die Wand).
  Weitere Themen-Props nach gleichem Muster (z. B. Panzer, Auto-Explosionszeichnung) in `scene3d.py` ergänzen.
- Kamera ruhig: `shake: 0`, weiche Ease-Fahrten, Zooms nur mit Grund (Leinwand-Chart, Personen, Zahlen).
- Beispiel: `examples/nvidia_news_studio_spec.py` → `demo/nvidia_news_studio_TEST.mp4`.

## Cinematic Newsroom v4 (aktueller Stand, Nutzer-Brief „nvidia_news_studio verbessern“, dunkel gewünscht)
- Eine Konfigurationsdatei pro Video: `examples/nvidia_cinematic.json` → `python -m toonfin.cine cfg.json out.mp4`
  (`--preview` = 30 fps, `--stills 1,5` = Standbilder). Abschnitte = Kapitel; Kamera-Keys, Karten (`at_word`,
  `until_word`), Props, Stimmung (`mood`/`mood_keys`), `dutch`, `slowmo`, `trans`, Musik-Modus, Cues pro Kapitel.
- Set `newsroom` (scene3d): dunkel, Spiegelboden, Bühne mit Ring + runder Hängelampe (Match-Cut-Ziel), Chart-Wand mit
  Standby-Ticker, Sitzungssaal-Zone (Stuhl-Lichter als Prop `chairlights`), Kapitol-Screen links, Hook-Raum mit GPU
  (grünes Kantenlicht). Props: `gpu`, `columns` (Börsenwert-Säulen), `money`, `chairlights`.
- Panda-Integration (`look.panda_light`): Licht-Angleich, Kantenlicht, Schatten in Lichtrichtung, Kontaktschatten,
  Bodenspiegelung; Blinzeln (nur Posen in `studio.BLINK`, Augen automatisch erkannt).
- Hologramm-Panels im Raum (`holo: [x,y,z]`, `wm`, `yaw`) mit typ-eigenen Auftritten; Kalender reißt ab und fliegt in die
  Kamera. Übergänge `match`, `objwipe`, `whip`, `zoom`. Filmlook (`look.film`), Untertitel `cap_style: lower` (weiß,
  Schlüsselwörter farbig, unteres Drittel über der Safe Zone). Loop-Ende (`loop`) = erstes Bild.
- Sound (`toonfin/cine.py`): Stereo, Stimmkette (Hochpass, Kompressor, De-Esser, kurzer Raum), Musik `score()` mit
  Dur/Moll/Auflösung + Ducking −9 dB, Stille vor Impacts (`silence_gap`), −14 LUFS, True Peak ≤ −1,2 dBTP.
- Chart-Kursverlauf ist Platzhalter-Form (im Config-`_doc` vermerkt), im Video steht kein „Beispielverlauf“.

## Clean-Studio 20 s (aktuell, Nutzer-Feedback zu v4)
- **Tests immer nur 20 s** (`examples/nvidia_20s.json`, ~54 Wörter, `tts_length_scale` für die Platzhalter-Stimme).
- **Hintergrund immer clean weiß mit schwarzen Stühlen** (`brightstudio` Saal A), kein Neon, kein Filmlook, keine
  Farbtönung. Saal-Ausstattung `_hall_dressing`: Bühne mit schwarzer Kante, Seitenpaneele, Pflanzen (grüner Akzent),
  Rednerpult mit grünem Streifen, Wandbilder. Keine Hängeleuchten (wirken von unten wie Striche).
- **Bildaufbau wie Referenz „finanzlehre“:** farbige Schlagzeile (`marker`, y≈235) oben, Info auf der Wandleinwand
  (`screen`: ticker, mcap, vote, dateblock) darunter, Panda frei darunter. Kamera leicht erhöht (y 3.4–4.4 m,
  Ziel y 2.6, fov 40–42), damit die Leinwand ganz über dem Kopf liegt. Untertitel: einzelnes gelbes Wort über dem Kopf
  (`cap_style: word`).
- **Nichts überlappt den Panda (automatisch):** Leinwand-/Raum-Inhalte werden hinter dem Panda gezeichnet; jede
  Bildschirm-Einblendung wird per `studio.keep_off` über den Kopf (inkl. Untertitel-Zeile) geschoben und notfalls
  verkleinert. Panda-Umriss in `Studio._set_pbox`.
- **Kamera cinematisch/clean:** pro Einstellung eine ruhige Fahrt (Kran, Slider, kleiner Orbit, Rückfahrt),
  `look.shot_cams: true` = jede Einstellung nutzt nur ihre eigenen Keys → harte, saubere Zonenwechsel ohne Zwischenflug.
  Letzte Einstellung endet auf dem Startbild (Loop inkl. Panda + Leinwand).
- **Sound weniger generisch:** UI-Cues aus `toonfin/sfx/uisfx/` (CC0, npm `uisfx`), Whooshs neu (`cine_whoosh`: Doppler-
  Bandpass, Luft-Layer, 4 Varianten, nie zweimal derselbe), Impact mit Punch, gemeinsamer kurzer Raumhall `fx_room`.
  Cues auch per `at_word`.
- QA: `python -m toonfin.cine cfg.json out.mp4 --sheet 16` → Kontaktbogen `<out>_work/sheet.png` vor jedem Render prüfen.

## Referenz-Stil „Geldwolf“ (aktuell, Nutzer: Zooms, Bilder, Grafiken, Farbstil wie die 2 Referenz-Shorts)
- Config `examples/nvidia_20s_gw.json`, Grafiken `toonfin/gwstyle.py` (Schrift Inter Display, OFL, `fonts/`).
- **Pro Beat:** schwarze Schlagzeile oben (`title2`, y≈215, Schlüsselwort in `*Sternchen*` farbig: grün/rot/lila/gold)
  + **genau eine Karte** darunter (y≈470, ~540 px breit, runde Ecken, weicher Schatten, Pop-in):
  `photo` (Bild + Label-Pille unten links + Badge oben rechts, Bilder aus eigener 3D-Welt `gpu`/`boardroom`/`chipwall`
  oder `emoji:<name>:sky`), `widget` dunkel/hell (`line` zeichnet sich, grauer Verlauf + farbiger Sprung; `big`
  Zahl; `bars`), `cal`, `profile` (Folgen-Pille → „Gefolgt“). Pillen/Badges per `at_word`.
- **Zooms wie Referenz:** jeder Satzteil ein Beat mit hartem Schnitt im Wechsel Totale (Panda ganz, Kopf ≈990 px) /
  Halbnah (Oberkörper groß, Kopf ≈820 px), minimale Push-Fahrt pro Beat. Gleiche Karte über den Schnitt: `at: -2`
  (kein erneutes Ploppen), neue Badge.
- Hintergrund: Studio weich gezeichnet + aufgehellt (`look.bg_soft: [6, 0.35]`). Untertitel: kleines dunkles Wort mit
  weißer Kontur über dem Kopf (`cap_font: inter`, `cap_case: orig`). Unten Pille „Keine Anlageberatung“ (`look.disclaimer`).
- Posen: `zeigen` (Zeigefinger) in Halbnah, `ueberrascht` bei „Aber“, `selbstbewusst`, sonst `mikrofon`.

## Info-Fokus (aktuell, Nutzer: Fokus auf Infos statt Panda, professionellere Übergänge, lebendigere Animationen)
- Config `examples/nvidia_20s_info.json`. **Karten groß** (≈880–900 px breit, Mitte y≈640), Schlagzeile y≈190 (72 px).
  **Panda klein unten links** (`world [-1.2, 7.0, 2.3]`, Kopf ≈1240 px), keine Panda-Nahaufnahmen, eine Pose.
- **Kamera:** eine durchgehende ruhige Drift über das ganze Video (`shot_cams: false`, Keys nur in Beat 1/5/9),
  Hintergrund stark weich + hell (`bg_soft: [12, 0.8]`).
- **Übergänge:** `look.carry_exit` – die Karten des vorigen Beats schieben sich nach links raus (Bewegungsunschärfe),
  die neue Karte federt von rechts rein; Schlagzeile hebt sich Wort für Wort raus, die neue steigt Wort für Wort ein
  (wartet 0,24 s). Gleiche Karte über mehrere Beats per `id` (bleibt stehen, nur Badge wechselt).
- **Animationen (gwstyle):** Chart mit Leuchtspur + Flächenverlauf + pulsierenden Ringen, Balken mit Feder + mitzählenden
  Werten, Ken-Burns im Bild, Kalender blättert um und wird rot eingekreist, Folgen-Knopf mit Tipp-Welle, `sticker`
  (3D-Emoji fliegt mit Drehung an die Kartenecke, schwebt), `burst` (Konfetti + Funken), Markierung hinter dem
  Schlüsselwort, `punch_words` (kurzer Punch-Zoom der Karte auf ein Wort). Sticker nie über Karten-Text.

## News-Studio v5 (allgemeine News, Nutzer-Brief „Phasen A–G“) – in Arbeit
- **Hell bleibt Grundlook** (Nutzer hat dunkel/Neon/Filmlook nach v4 abgelehnt), Tiefe kommt aus Kontrast im Set:
  Set `newsstudio` (scene3d): Eichen-Lamellenwand hinter der Bühne, anthrazit Decke mit leuchtenden Lichtfeldern,
  Spiegelboden (`reflect` 0,13, weich `reflect_blur`), anthrazit Möbel, schwarze Stühle, dunkle Wand-Bildschirme.
  Zonen: A Bühne (x=0, Bildschirm `main`, Türme `tower_l/r`, Moderationstisch), B Chart-Wand (x 20–34, `wall`),
  C Sitzungssaal (x≈−30, `board`), D Detail-Tisch (x=9, z=6, liegender Screen `desk`).
- **Bildschirme nie leer:** `screens` im Config (global) + pro Abschnitt (szenenspezifisch, `at_word`), Arten in
  `gwstyle.screen_tex`: `standby` (Marke atmet, Lichtstreifen, LIVE, Laufband), `tower`, `headline` (Tag + *Keyword*),
  `chart` (zeichnet sich, `marks` mit Callouts), `number`, `logo`, `picture`. Wechsel mit hellem Wisch (0,45 s).
- **Stimmungslicht ohne Farbschleier:** LED-Leisten im Set (`mood_strips`) nehmen die Stimmung an (neutral blau, `up`
  grün, `down` rot), weich über 0,8 s. Kein `wash`, kein Filmlook.
- Untertitel `cap_style: lower` weichen dem Panda aus (in die freie Bildhälfte, sonst unter die Füße), `cap_chars`.
- Testclip Phase A: `examples/news_v5_phaseA.json` → `demo/news_v5_phaseA_set_licht.mp4`.

## Weiße News ohne Panda (Nutzerwunsch: nur News im Vordergrund, Retention-Clips, News-Art immer sichtbar)
- Config `examples/nvidia_news_white.json` → `python3 tools/news_white.py cfg.json out.mp4` (`--stills 1,5`).
  Baut aus Abschnitten (Text + `category` + Elemente mit `at_word`/`until_word`/`<key>_word`) einen `pandanews`-Plan
  mit `no_panda: true` (Engine `pandanews.py`, weißer Hintergrund, Seiten schieben sich mit Bewegungsunschärfe rein).
- **Feste News-Leiste oben** (`newsbar`, y≈178): farbige Kategorie-Pille mit Icon (EILMELDUNG rot, PERSONALIE blau,
  BÖRSE grün, POLITIK lila, TERMIN gold, FAZIT schwarz), kippt beim Wechsel der News-Art um + Lichtwisch, rechts die
  Unterzeile, LIVE-Punkt, dünne Fortschrittslinie (Retention).
- Clips: `breaking`, `logo` (Logo aus `toonfin/logos/` oder Lucide-`icon` auf großer Scheibe mit Pulsringen),
  `illus` neu: `caricature` (Karikatur: großer Kopf, Lederjacke, Namensschild), `chip` (Chip-Skizze, zerlegt sich),
  `capitol` (Kapitol-Skizze, Fahne, Tag); dazu alle bisherigen (`rocket`, `calendar`, `bars`, `stamp` …).
  Headline y=330, Illustrationen unter y=540 (`layout.clip_top`), Untertitel y=1480.

## TR-Clip-Design (Nutzerwunsch: Clip-Design der Session „Animationen für TikTok-Retention“)
- Clips kommen aus der Engine auf Branch `claude/tiktok-animations-retention-hdg590`, Ordner `tiktok-clips/`
  (Node + Playwright, `theme: "tr"`, Typen `trComeback`, `trHeadline`, `trMetric`, `trBars`, `trWarn`, `trStat` …).
  Storyboard: `examples/nvidia_news_tr_storyboard.json` (Szenendauern = Stimm-Abschnitte), dort rendern mit
  `node render.cjs storyboards/<name>.json --alpha` (ProRes 4444 mit Alpha + Stereo-SFX).
- Zusammensetzen: `python3 tools/compose_tr.py storyboard.json clips_dir voice.wav words.json out.mp4`
  → weißer Hintergrund, Karten automatisch vertikal zentriert (Mitte y≈760), Untertitel in Versalien mit gelbem
  aktivem Wort (y≈1340), Stimme + Clip-SFX, −14 LUFS / TP −1,5. Tag-Pille der Karte zeigt die News-Art.
- Beispiel: `demo/nvidia_news_tr_design.mp4` (20,35 s, TTS-Platzhalterstimme).
- **Inhalt aus dem Code** (Nutzer: „Aus dem Code“): Storyboard aus `tiktok-clips/storyboards/` übernehmen (Szenen,
  Karten, Texte, Fakten), für 20 s Szenen auswählen + Skript kürzen, dann `python3 tools/tr_voice.py sb.json work/`
  (Stimme + Wörter + Dauern) → Clips rendern → `compose_tr.py`. Beispiel: `examples/nvidia_huang_tr_20s_storyboard.json`
  (aus `nvidia-huang-zurueck-v2.json`) → `demo/nvidia_huang_tr_code_20s.mp4`.
- **Mit Panda + Zooms** (Nutzer: Panda zurück, immer mit Beinen und Schuhen, mit Zoom, professionell):
  `python3 tools/compose_tr_panda.py examples/nvidia_huang_tr_panda.json out.mp4` (`--stills 1.0,6.0` zum Prüfen).
  Panda unten links ganz im Bild (`panda` x 235, Füße y 1690, Höhe 600), am Fuß verankert (kein Springen beim
  Posenwechsel), weicher Bodenschatten, Atmen, Posenwechsel per Squash + Hüpfer auf Wörter (`poses`).
  **Nur Ganzkörper-Posen mit Schuhen** (`FULL_BODY` im Skript); `arme_verschraenkt`, `kaffee`, `mikrofon`,
  `zeigen_tablet` sind gesperrt (Beine/Schuhe abgeschnitten). Karten oben (y 170–1015, max. 880 px breit, bleiben
  ganz im Bild und nie im Panda-Bereich), langsamer Push pro Szene, `zooms`: `card` = Punch-in auf einen Fokuspunkt
  der Karte, `frame` = Reaktions-Zoom aufs ganze Bild nahe den Füßen (Füße bleiben drin), Whoosh je Zoom.
  Untertitel rechts neben dem Panda (x 700, y 1478, 2 Wörter). Beispiel: `demo/nvidia_huang_tr_panda_20s.mp4`.

## Panda am Börsenschreibtisch (Nutzerwunsch: eigene Stimme, Panda sitzt hinter Börsentisch, Mund bewegt sich)
- `python3 tools/compose_tr_desk.py examples/tr_karte_saveback_desk.json out.mp4` (`--stills 3.2,22` zum Prüfen).
- Ton: eigene Aufnahme des Nutzers extrahieren → `tools/voice_match.py raw.wav match.wav 8` → `highpass 80, afftdn 6,
  agate, deesser 0,5, Kompressor 1,7:1` → Whisper-Wörter, Fachbegriffe/Zahlen von Hand korrigieren (`words.json`).
- Karten: passendes Storyboard aus `tiktok-clips/storyboards/` (hier `tr-karte-saveback`), Szenendauern + `at` der
  Listenpunkte auf die Wortzeiten der Stimme legen → `examples/tr_karte_saveback_storyboard.json`, mit `--alpha` rendern.
- Bild: weißer Hintergrund, Karten oben (y 120–905, max. 900 px), Panda Mitte (Füße hinter dem Tisch, Höhe 760),
  nur sprechfähige Posen (`TALK` im Skript), Mund nach Stimm-Lautheit (pandaface, 5 Öffnungen, auf 4 Frames gehalten),
  Blinzeln, Nicken beim Sprechen, Posenwechsel mit kleinem Hüpfer. Tisch: Monitore links/rechts mit animiertem
  Linien-/Kerzenchart (ohne Zahlen, hinter dem Panda), Tasse, Tastatur, Frontpanel mit grünem Akzent, Laufband
  (`ticker`), Untertiteln (3 Wörter, aktives Wort gelb) und „Keine Anlageberatung“.
- Zooms dezent: `card` 1,07–1,08 auf Kartenpunkte, `frame` 1,08–1,1 auf den Panda bei „Regel“/„Herzstück“/„Nachteile“.
  Sound zurückhaltend: Clip-SFX −9 dB, nur leise Whooshs bei Kamera-Zooms.
- Ergebnis: `demo/tr_karte_saveback_panda_desk.mp4` (63,2 s).
- **v2 nach Referenz-Video (Nutzer: Mund + Gestik verbessern, Zooms/Zoom-Sound/Tempo wie Referenz, News mehr im
  Vordergrund, mehr Animationen):** `demo/tr_karte_saveback_panda_desk_v2.mp4`.
  - Mund: Silben-Track (`mouth_track_v2`): Öffnung = Lautheit × Vokal-Anteil (250–1100 Hz), zu in Wortpausen, kurze
    Schließer in Silbentälern, Wechsel alle 2 Frames, höchstens 2 Stufen pro Wechsel.
  - Gestik: Pose ca. alle 2 s (Zeigestock zur Karte bei Fakten, Zeigefinger bei „Aber/Regel/Nachteile“, Mikrofon bei
    neuen Themen, Kaffee bei „Kleingeld“), Nicken auf betonte Silben, Neigung je Pose um die Hüfte, Wiegen beim Sprechen.
  - Kamera (`shots`: wide / news / panda) wie Referenz: rein ~0,45 s ease-in-out, raus ~0,35 s ease-out, Wechsel alle
    2–4 s; `news` = 1,17× auf die Karte (Oberkante bleibt sichtbar), `panda` = 1,24× auf den Panda. Zoom-Sound: kurzer
    heller Luft-Swish (rein steigend, raus fallend), `swish_gain` 0,3. Karten-Punch wird gedämpft, wenn die Kamera nah ist.
  - Karten größer (max. 960 px), Lichtwisch über jede neue Karte, alte Karte schrumpft zum Abgang weg (0,2 s).
  - 3D-Icons (`stickers`, Fluent 3D, `toonfin/emoji3d/`, u. a. credit_card, phone, gem, coin, euro, airplane, globe, car,
    coffee, stop) ploppen links/rechts neben dem Kopf auf, `bursts` = Münzregen bei Geldbeträgen; leiser Pop/Münz-Sound.
  - Untertitel als Ebene nach der Kamera (Panel-Innenfeld), bleiben bei Zooms an derselben Stelle.
- **v3 mit Remotion (Nutzer: Remotion, Emojis an den Seiten raus, besserer Mund, mehr Mimik/Gestik, bessere Zooms):**
  `demo/tr_karte_saveback_panda_desk_v3.mp4`. **Keine kleinen 3D-Emoji-Sticker und keinen Münzregen mehr.**
  - Ablauf: `python3 tools/prep_remotion.py examples/tr_karte_saveback_remotion.json` (Stimme, Ton-Mix, Panda-Bilder,
    Tisch, Zeitachse → `remotion/public/<name>/` + `remotion/src/generated/<name>.json`), dann in `remotion/`:
    `npx remotion render src/index.ts DeskShort out.mp4 --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --concurrency=4 --crf=17`
    (`npm install` einmalig; public/, generated/ und node_modules sind nicht im Repo).
  - Stimme: `tools/voice_bright.py raw.wav voice.wav` (dumpfe Handy-Aufnahme: Match-EQ 14, −9 dB @400 Hz, Exciter für Luft,
    De-Esser, Kompressor 2,5:1).
  - Mund (`toonfin/pandarig.py`): Mundform je Laut aus dem Text (deutsche Buchstaben→Viseme, Zahlen ausgeschrieben:
    A, E, I, O, U, MBP, FV, Konsonant, Ruhe), Öffnung aus der Lautheit, Zähne + Zunge, Mund 12 % größer.
    Mimik: Augenbrauen hoch bei Zahlen/positiven Wörtern, zusammengezogen + Kopf schräg bei „aber/kein/nur/Nachteile“,
    Blinzeln über 4 Frames (nur Posen mit erkannten Brauen/Augen: mikrofon, selbstbewusst, kaffee, zeigestock).
    Blickrichtung (Pupillen verschieben) ist **nicht** sauber machbar → nicht verwenden.
  - Gestik: Posenwechsel spätestens alle 2,4 s (`max_hold`), Squash + Hüpfer + nachfedernde Drehung, Nicken auf Akzente.
  - Kamera: `wide` / `news` 1,17× / `panda` 1,24× / `close` 1,5× (Halbnah wie Referenz, leichte Drift, kleine Punch-Zooms
    auf betonte Silben). Beim Zoom wird das Untertitelfeld zur durchgehenden dunklen Bauchbinde.
  - Karten (Remotion): federnder 3D-Auftritt, Lichtwisch, Mikro-Punch auf jeden Listenpunkt, Schrumpf-Abgang.
  - Untertitel: Wort-für-Wort (gesprochene Wörter weiß, kommende gedimmt, aktives gelb mit Feder-Pop).
- **v4 (Nutzer: kein krasses Zoomen, ruhiger, cleaner) – aktueller Stand:** `demo/tr_karte_saveback_panda_desk_v4.mp4`.
  - **Zooms nur auf die Clips, nie auf den Panda** (`panda`/`close` gestrichen). Nur `wide` und `news` 1,10×, rein 0,7 s /
    raus 0,6 s (weich), ca. 1 Zoom pro Themenblock (hier 6 in 63 s), sonst Totale.
  - Swish leiser (`swish_gain` 0,14), nur bei echten Zoom-Wechseln. **Pop-Sound bei jedem neuen Clip oben** (`pop_gain` 0,22).
  - Clean: kein 3D-Kippen, kein Lichtwisch, Listenpunkt-Punch nur 1,5 %, Posenwechsel höchstens alle 3,2 s, kleiner Hüpfer.
  - **Austaktung:** jeder Listenpunkt/jede Pille erscheint 0,12 s vor dem Wort, das ihn ausspricht (Wortzeiten aus
    `words.json`), danach Clips neu rendern.
- **v5/v6 (Nutzer: Stimme nicht verändern, Pop wie Retention-Clips, keine Monitore, Tasse, Zoom sauber) – aktueller Stand:**
  `demo/tr_karte_saveback_panda_desk_v6.mp4` (v5 = gleiches Bild ohne Riser).
  - **Stimme 1:1 Originalspur** (`voice` = extrahierte Rohspur, keine Kette, kein Loudnorm; Mix bleibt auf Originalpegel,
    hier −19,7 LUFS). `voice_bright.py` nur noch auf ausdrücklichen Wunsch.
  - **Pop = `pop-intro` der Retention-Engine** (steckt in jedem Clip-Ton, „POP 7“, 0,12 s nach Clip-Start): Clip-Ton in
    Originallautstärke (`sfx_db: 0`), kein eigener Pop dazu.
  - **Keine Monitore.** Tisch nur mit Tastatur + **Bitcoin-Tasse** links (vom Panda aus rechts, `btc_mug` in prep_remotion).
  - **Zoom nur auf der Clip-Ebene:** Panda, Tisch, Laufband, Untertitel bleiben immer exakt gleich; der Clip wächst
    weich (1,10×) und bleibt im Bereich y 40–930, max. 1040 px breit.
  - **Eigene Akzent-Sounds** (`toonfin/sfxsynth.py`, nachgebaut nach Nutzer-Referenz „Steal my favorite Sound Effects“,
    nicht kopiert): `riser` (metallisch, endet auf dem Moment) für Hook/wichtige Infos, `punch_riser` (mit Schlag am
    Ende), `typing` (Laptop-Tippen) für Zitate/Text, der sich aufbaut. Config `fx: [{name, end|at|word, dur, gain}]`.
    Hörprobe: `demo/sfx_vorschau_riser_punch_typing.mp3`. Typing nur, wo Text wirklich getippt erscheint.
- **v7 (Nutzer: Pop NUR wenn ein neuer Clip erscheint, Whooshs leiser, Stimme lauter/im Vordergrund):**
  `demo/tr_karte_saveback_panda_desk_v7.mp4`.
  - Clips mit `"sfxOnly": ["pop-intro"]` im Storyboard → jeder Clip hat nur noch seinen Einblend-Pop (0,12 s), keine
    Pops/Whooshs bei Listenpunkten. Nur Ton neu: `node render.cjs storyboards/<name>.json --alpha --remix` (14 s).
  - Stimme: reiner Gain auf `voice_lufs: -15` + Limiter nur für Spitzen (0,14 % der Samples), kein EQ/keine Kompression.
    Clip-Pop `sfx_db: -4` (sonst Spitzen mit der Stimme), Swish `swish_gain: 0,06`, Sicherheits-Limiter am Mix-Ende.
- **v8 (Nutzer: Panda soll reagieren, Hand-/Stock-Gesten passend zur Szene, natürlicher bewegen, mehr Mimik/Gestik,
  Mund immer synchron, Clips bleiben im Vordergrund):** `demo/tr_karte_saveback_panda_desk_v8.mp4`.
  - **Cut-out-Rig** `toonfin/pandaparts.py`: jede Pose zerlegt in Körper, Kopf (dreht um den Hals, Mund/Brauen/Lider aus
    pandarig), Arm (`zeigestock`: Unterarm + Stock um den Ellbogen, `zeigen`: Arm um die Schulter) und Mikrofon-Hand.
    Prüfbild: `pandaparts.preview(pose, out.png)`. Neue Pose = Kopf-Ellipse + Hals-Punkt in `HEAD` eintragen.
  - Bewegung (prep_remotion, nach Animations-Grundregeln: Kopf führt, Körper folgt, Antizipation + Überschwingen, nicht
    jede Silbe animieren): Atmen, langsames Wiegen, Gewichtsverlagerung alle 4–7 s, Kopf-Mikrobewegung beim Sprechen,
    Nicken auf Akzente. **Reaktionen aus dem Inhalt:** neuer Clip → Kopf hebt sich zum Clip + Stock tippt hin,
    Listenpunkt → Stock-/Finger-Tipp 0,1 s vor dem Wort, Zahl → Staunen (Kopf zurück, Brauen hoch), Verneinung
    („kein/nicht/Nachteile“) → Kopfschütteln, Positives („kostenlos/automatisch/zurück“) → Doppel-Nicken,
    Skepsis → Kopf schief. Posenwechsel: ducken → wechseln → Arm schwingt hoch, Kopf federt nach.
  - Panda-Größe/Position unverändert, Zoom weiter nur auf der Clip-Ebene; Ton identisch zu v7.
- **v9 (Nutzer: keine Doppelungen/Abschneider am Kopf, mehr Handgesten, Karten vom weißen Grund abheben):**
  `demo/tr_karte_saveback_panda_desk_v9.mp4`.
  - Kopf-Maske ohne Ellipsen-Schnitt: alles über der Kinnlinie inkl. Wangen-Kontur und loser Strähnen gehört zum Kopf,
    Körper ohne Konturreste/Krümel, Hals als einfarbiges Fellband (kein Spalt beim Kopfheben).
  - **Gesten-Posen** (`pandaparts.GESTURE`): Körper einer Bild-Pose mit Handgeste + sprechender Kopf einer anderen Pose
    (gleicher Hals, gleiche Kopfbreite): `finger` (Zeigefinger hoch, tipp_geben; wackelt bei „nicht“), `daumen`
    (Daumen hoch, aus tipp_geben + umgefärbter Hand aus hoodie_daumen → `toonfin/panda/daumen.png`), `winken`,
    `jubel` (zwei Fäuste pumpen, begeistert + Kopf von kaffee). Grüne Glanzstriche werden entfernt.
    Einsatz: winken zum Einstieg, finger bei „Regel“/„Nachteile“, jubel beim „Herzstück“, daumen bei „automatisch“.
  - Karten: weicher Schlagschatten (drop-shadow) + leiser, atmender Akzent-Schein dahinter → helle Clips heben sich ab.
- **v10 (Nutzer: kein Mikrofon, Körper muss immer zusammenbleiben, Augen immer offen, immer Anzug, Gesten auch mit der
  anderen Hand / zur anderen Seite):** `demo/tr_karte_saveback_panda_desk_v10.mp4`.
  - `mikrofon` nicht mehr verwenden. Kein Kopf mit zusammengekniffenen Augen: `kaffee` und `jubel` bekommen den Kopf von
    `selbstbewusst` (Augen offen).
  - Zeige-Arm (`zeigen`) ist fest am Körper (keine Schulter-Naht); Betonung über den ganzen Körper. Andere Hände drehen nur
    leicht am Ellbogen/Handgelenk (Einschwingen max. ~14°, Tipps ~5–8°).
  - Gespiegelte Gesten: Pose mit Endung `_l` (z. B. `finger_l`, `daumen_l`, `zeigen_l`, `zeigestock_l`) = andere Hand /
    andere Seite; der Panda rückt dabei weich 55 px nach rechts (Abstand zur Tasse).
  - Blinzeln nur noch halb (Lid max. 55 %), damit die Augen immer sichtbar bleiben.
- **v11 (Nutzer: Kopf immer am Körper, Mund immer an der richtigen Stelle und ganz sichtbar, nichts unterbrochen, gut
  austaktiert):** `demo/tr_karte_saveback_panda_desk_v11.mp4`.
  - Kopf-Versatz weich begrenzt (tanh): seitlich ±2,5 px, hoch −2 / runter +4,5 px, Drehung ±4,5°. Größere Betonung
    (Nicken) geht über den ganzen Körper, damit der Hals nie aufreißt.
  - Spender-Köpfe (Gesten-Posen) sitzen 5 px tiefer → keine Naht zwischen Kinn und Kragen.
  - Arm-Ebene nur das eigene zusammenhängende Stück (kein Wangen-Strich neben dem Kopf); `kaffee` ohne Rest-Pixel am Hals.
  - Geprüft: 0 Mund-Pixel außerhalb der Kopfmaske für alle Köpfe und Viseme → Mund nie abgeschnitten.
- **v12 (Nutzer: „Kopf muss am Körper dran sein … es muss die ganze Zeit eine Figur bleiben“):**
  `demo/tr_karte_saveback_panda_desk_v12.mp4`.
  - **Keine Spender-Köpfe mehr.** Jede Pose spricht mit ihrem **eigenen** Kopf (`GESTURE` finger/daumen/winken = eigener
    Kopf; Mund-Positionen in `pandaface.MOUTH/ERASE` für tipp_geben, daumen, winken neu vermessen). `jubel` (begeistert,
    Mund zu nah am Kinn) und `kaffee` (zugekniffene Augen) nicht mehr verwenden.
  - **Kopf starr am Körper:** Körperbild behält den Kopf (`pandaparts.body(img, keep_head=True)`), der sprechende Kopf liegt
    deckungsgleich darüber; kein Kopf-Versatz, keine eigene Kopfdrehung. Nicken/Schütteln/Neigen läuft über den ganzen
    Körper (`bdx/bdy/bang`). Nur Hände/Stock drehen noch am Ellbogen.
  - Gesten-Köpfe (tipp_geben, daumen): Brauen ja (`BROWS`), Blinzeln nein (Lid-Maske passt nicht); winken weder noch.
- **v13 (Nutzer: cleaner, Panda 2D „wie er dasteht“, nichts aus dem Panda rausgenommen, Mund sitzt immer, News
  professionell, neue Skills nutzen):** `demo/tr_karte_saveback_panda_desk_v13.mp4`.
  - **Ganze 2D-Figur** (`"whole_figure": true` im Config): jede Pose ist das komplette Original-Bild, keine Arm-/Stock-
    Ebenen mehr (`pandaparts.body(img, keep_head=True, keep_arms=True)`). Nur Mund/Brauen werden auf dem eigenen Gesicht
    gezeichnet; alle Bewegung (Atmen, Wiegen, Nicken, Betonung zum Clip) läuft über die ganze Figur.
  - **Skill-Einblendungen** (Plugins `graph`, `minimal-graphics`, `breakdown` …): mit
    `tools/make_skill_insert.py` als Karten-Clip mit Alpha + Retention-Pop bauen und als Szene ins Storyboard setzen
    (hier `05b`: graph-Chart „Bis zu 180 € im Jahr“, 12 Balken à max. 15 €, Theme `mint`, Spec `examples/inserts/`).
    Python-Playwright 1.63.0 passend zum vorinstallierten Chromium (`pip install playwright==1.63.0`).
    `breakdown` braucht three.js von cdn.jsdelivr.net (im Netz gesperrt) → per `page.route` aus dem npm-Paket `three`
    bedienen. minimal-graphics `flow` wirkt im Karten-Format zu leer → für TR-Clips nicht verwenden.
  - Untertitel: aktives Wort wächst mit Rand (`margin`), Wörter kleben nie aneinander.
- **v14 (Nutzer: mehr Moves, Mimik und Gestik je nach Ton und Skript, nicht immer nur Stock/Finger, echter wirken):**
  `demo/tr_karte_saveback_panda_desk_v14.mp4`.
  - **Stimmung pro Satzteil** (`toonfin/mood.py`): Text-Sentiment mit german-sentiment-bert (Oliver Guhr, MIT) als ONNX
    (`onnx/model.onnx` + `vocab.txt` von huggingface nach `/tmp/claude-0/models/gsent`, `GSENT_DIR`; `pip install
    onnxruntime tokenizers`, kein torch nötig) + Stimme (Lautheit/Tonhöhe, z-Werte pro Satzteil) + Signalwörter →
    begeistert / positiv / ernst / warnend / frage / ruhig / neutral. Ausgabe `public/<name>/mood.json`.
  - **Posen automatisch nach Stimmung** (`"auto_poses": true`, `first_pose`, `min_pose_gap` 1,6 s; `POSE_BY_MOOD` in
    prep_remotion): Geste 0,15 s vor dem Satzteil, neuer Clip + neutraler Satz → Zeige-Pose, nie dieselbe Pose zweimal
    hintereinander, lange Satzteile bekommen eine zweite Geste. Ergebnis `poses_auto.json`.
  - **Neue Sprech-Posen** mit eigenem Kopf (MOUTH/ERASE/HEAD vermessen, 0 Mund-Pixel außerhalb des Kopfes):
    `nachdenklich` (Frage), `arme_verschraenkt` (ernst/Warnung), `laptop` (ruhig/positiv), `zeigen_tablet` (Fakten).
    Weiter gesperrt: `begeistert` (Mund schmiert), `ueberrascht` (Hand am Mund), `traurig`/`wuetend` (keine Brille),
    `augenzwinkern`/`kaffee` (Auge zu), `mikrofon`.
  - **Mimik/Bewegung nach Stimmung:** Brauen (hoch bei begeistert/frage, zusammen bei warnend/ernst), Mund weiter bei
    begeistert, kleiner bei ernst/ruhig; begeistert hüpft auf Akzente, positiv nickt federnd, warnend lehnt sich vor,
    ernst lehnt sich zurück, frage neigt sich schräg, ernst/ruhig wiegt weniger.
  - **Kopfgröße/Halshöhe angeglichen:** jede Pose wird auf die Kopfbreite von `zeigestock` skaliert (0,75–1,3×) und über
    `oy` so verschoben, dass der Hals immer gleich hoch sitzt (DeskShort `P.oy`).
  - Recherche: Rhubarb Lip Sync (nur Mundformen, Englisch), LivePortrait (Tier-Modus nicht kommerziell, GPU),
    Audio2Face (nur 3D) → nicht genutzt.

## Panda-Referenzbögen für spätere Posen (vom Nutzer, „für später zum Nutzen“)
- `toonfin/panda_ref/sheet1_aktionen_mimiken_finanz.png` (Aktionen & Gestiken, Mimiken & Emotionen, Finanz-Actions) und
  `toonfin/panda_ref/sheet2_beschriftet.png` (gleiche Figur, jede Pose beschriftet: Lächeln … Beten, Zeigen … Entspannen,
  Aktien kaufen/verkaufen, Chart analysieren, To the Moon, Buy the Dip, HODL, Dividende, Rendite, Short, All In …).
- Gleicher Panda (Brille, schwarzer Anzug, Krawatte) → Vorlage für neue Sprech-Posen. Bögen haben dunkelgrünen Grund mit
  Glow: zum Nutzen freistellen (Glow entfernen), hochskalieren, Mund/Kopf vermessen wie in v14 (MOUTH/ERASE/HEAD).
  Regeln bleiben: Augen offen (kein Zwinkern/Schlafen/Sonnenbrille als Sprech-Pose), immer Anzug, Weißer Video-Hintergrund.

## News-Short mit Stimmklon (Nutzer: Video eines anderen Creators als Themen-Vorlage, „ca. 30 s mit Clips und Panda“)
- **Fremde Videos nur als Themen-Vorlage:** nicht deren Stimme/Bild/Wortlaut übernehmen. Transkribieren, Fakten im Netz
  prüfen (Stand + Quellen im Storyboard-`_doc`), eigenes neutrales Skript (~70 Wörter ≈ 30 s), Stimmklon des Nutzers.
- Beispiel `examples/frauenhaus_storyboard.json` + `examples/frauenhaus_remotion.json` →
  `demo/frauenhaus_sachsen_anhalt_panda_30s.mp4` (Composition `DeskShort-frauenhaus` in `remotion/src/Root.tsx`).
- Stimmklon: Sätze, die Whisper falsch versteht („Bohne Ausnahme“, „geht“ statt „gilt“), einzeln mit anderem `--seed`
  neu erzeugen und einsetzen; Pausen > 0,55 s anhand der Wortzeiten auf 0,42 s kürzen (Klon macht ~1,3 s Pausen).
  `words.json` für prep_remotion = `{"words": [...]}`.
- Ernste Themen: `"tone": "ernst"` im Config → nie begeistert/positiv (keine Hüpfer, kein Daumen hoch).
  Ordnungszahlen („1. Januar“) beenden keinen Satzteil mehr.

## Auffällige News-Clips + Referenz-Posen (Nutzer: Clips viel auffälliger, Zeitungsartikel, Charts, Skills, Posen aus den Bögen)
- `demo/frauenhaus_sachsen_anhalt_panda_30s_v2.mp4`, Storyboard `examples/frauenhaus_v2_storyboard.json`, Config
  `examples/frauenhaus_v2_remotion.json` (Composition `DeskShort-frauenhaus2`).
- **Neue Clip-Typen** `clips_extra/news.js` → nach `tiktok-clips/engine/news.js` kopieren und in `engine/player.html` (+ Vorschau
  in `render.cjs`) nach `tr.js` laden: `trNewspaper` (Zeitung wirbelt rein, Schlüsselwort gelb markiert, Foto-Illustration,
  Spalten, EILT-Stempel; Kopf „Panda News“, keine echten Zeitungsmarken) und `trHouses` (n Häuser, Lichter gehen aus, ✕, Stempel).
- Starke vorhandene Typen dazu: `trDossier` (Akte/Erlass mit Stempel), `trStrike` (alt durchgestrichen → neu), `trYear`
  (Jahr rollt, Balken bleibt halb), Sticker als Stempel unter der Karte.
- **graph-Skill auf Deutsch:** Skill-Ordner kopieren (nicht das Plugin ändern) und in `assets/template.html`
  `toLocaleString('de-DE')`, `'Quelle: '`, linker Rand `W * 0.15` setzen; `"good": "down"` = Lücke/Anstieg in Rot.
  Nur echte Zahlen (hier 7.700 vorhandene vs. 21.000 nötige Frauenhaus-Plätze, Istanbul-Konvention, Statista).
  Einblendung ≥ 3 s, sonst sind die Balken nicht fertig.
- **Posen aus den Referenzbögen** (`toonfin/panda/`): `stopp`, `haende_huefte`, `laessig`, `schockiert`, `zeigen_hand`,
  `skeptisch`, `analyse` – aus `panda_ref/sheet2_beschriftet.png` ausgeschnitten (Grün-Grund weg, Grün-Saum entfärbt),
  Real-ESRGAN anime_6B (Gewichte von github.com/xinntao/Real-ESRGAN, `tools/esrgan_np.py`), Kopf auf 490 px skaliert.
  Offene gezeichnete Münder hängen an der Nase → vorher mit Fellfarbe übermalen (sonst bleibt Rot/Schmiere), dann
  MOUTH/ERASE/HEAD eintragen. In `POSE_BY_MOOD`: warnend → stopp/schockiert, ernst → haende_huefte/skeptisch,
  frage → skeptisch/analyse, ruhig → laessig, neutral/Zeigen → zeigen_hand/analyse.

## Clean-Stil nach Referenzvideo (Nutzer: „nur mit der cleanen Figur, so wie in dem Video“)
- `"style": "clean"` im Remotion-Config (`examples/frauenhaus_clean_remotion.json`, Composition `DeskShort-frauenhaus3`)
  → `demo/frauenhaus_sachsen_anhalt_panda_clean.mp4`. Kein Tisch, keine Tasse, kein Laufband.
- Panda groß unten (Füße unter dem Bildrand, `feet` 2230, `h` 1120), Clips oben (y 170–900, ohne Farbschein).
- **Ein schwarzes Wort** (Versalien, ohne Satzzeichen) direkt über dem Kopf; folgt der Kopfhöhe der jeweiligen Pose.
- **Harte Schnitte Totale/Nah** (1,2×, Ursprung `clean.origin`) je Satzteil + minimaler Push – nur auf der Panda-Ebene,
  Clips bleiben ruhig. Dunkle Retention-Pille oben (`clean.pills`: „GLEICH: …“), „Keine Anlageberatung“ klein darunter.

## Panda-Stickman (Nutzer: „Panda Stickman aus dem Ausgangs-Panda“)
- Gepatchte Kopie des stick-figure-Skills (MIT) in `tools/stickpanda/` (Plugin selbst nicht ändern). Figur mit
  `"panda": true, "glasses": true` = Strichmännchen-Panda: schwarze Ohren, Augenflecken mit weißen Augen, Nase, graue runde
  Brille, schwarzes Sakko um die Strich-Wirbelsäule, weißes Hemd-V, dunkle Krawatte, dicke Ärmel mit schwarzen Pfoten,
  Schultern außen (sonst verdecken die Arme das Hemd). Alle Aktionen des Skills funktionieren (talk, point, cheer …).
- `python3 tools/stickpanda/scripts/render.py examples/stickpanda/<spec>.json --out demo/<name>.mp4` (`--still 2.5` zum Prüfen).
  Beispiel: `examples/stickpanda/crash-ruhe.json` → `demo/panda_stickman_crash_ruhe.mp4` (7,8 s, ohne Ton).

## Fuchs-Stil: Panda-Brustbild (Nutzer: „Panda genauso animieren wie den Fuchs“, Referenz wallstreet.fuchs)
- `demo/fox_tr_karte_panda_30s.mp4` (31 s). Composition `FoxShort-foxtr` in `remotion/src/Root.tsx`.
- **Vektor-Panda** `remotion/src/fox/PandaBust.tsx` (SVG, keine Bilder): nur Oberkörper, schaut unten aus dem Bild
  (Kopf-Oberkante bei ~0,56 der Höhe). Brille, Anzug, Krawatte, bernsteinfarbene Augen. Mimik über `Face`
  (`eyes` open/wide/half/happy, `gaze`, `brow`, `browTilt`, `smile`, `shock`, `blush`), Mund = 10 Viseme (`VIS`) × Öffnung
  aus `toonfin/pandarig.lipsync` (Laute aus dem Text + Lautheit). Gesten `Gesture`: finger, pointUp, point, thumb,
  chin, fists, cheeks (Hände fahren von unten rein). Extras: sweat, marks (Striche **neben** dem Kopf, nie in die
  Untertitel), question. „happy“-Augen bleiben offen (Augen immer sichtbar). Prüfbild: Composition `RigTest`.
- **Layout wie Referenz:** cremefarbener Grund mit Punkt-Textur + farbigem Schein pro Beat (`glow`), genau eine
  Grafik oben (`FoxGraphics.tsx`: card, number, emoji, payment, cap, rule, no, follow; 3D-Icons Fluent Emoji 3D, MIT,
  `assets/fox/emoji/`), dunkle Label-Pillen, Untertitel 1–3 Wörter Anton (OFL) kursiv schwarz mit weißer Kontur, über
  dem Kopf, Schlüsselwörter farbig (`hl`). Intro in eigener Abend-Stadt (`CityBg`, Plakate). „Keine Anlageberatung“ oben.
- Ablauf: Skript (`examples/fox_tr_karte_script.txt`) → Stimmklon (unten) → `python3 tools/prep_fox.py examples/fox_tr_karte.json`
  (Beats/Grafiken per Wort `word`+`nth`, Blinzeln, Blicke, Untertitel, Ton: Pop bei jeder neuen Grafik −7 dB, UI-Cues CC0,
  Stimme nur Gain auf −15 LUFS + Limiter) → bundle + `npx remotion render … FoxShort-foxtr`.
- **Stimmklon verbessert** `tools/voice_clone_best.py` (Chatterbox Multilingual, MIT, lokal): `gen` testet mehrere
  Referenz-Ausschnitte der echten Aufnahme und nimmt die ähnlichste, Sprecher-Embedding aus der ganzen Aufnahme,
  4 Varianten pro Satz; `pick` wählt per Whisper (Wortgenauigkeit) + Stimm-Ähnlichkeit, kürzt Pausen > 0,22 s.
  Danach höchstens leichtes Tempo (`rubberband tempo=1.08, formant=preserved`). Ähnlichkeit hier ~0,89.
  „zahlt dir“ hört Whisper auch in der echten Aufnahme als „zahlt ihr“ (Aussprache, kein Klonfehler).

## Fuchs-Stil v2 (Nutzer: neu gestalten, Blender, professioneller, cleaner Hintergrund, **Original-Panda**)
- `demo/fox_tr_karte_panda_v2_30s.mp4`, Composition `FoxShort-foxtr2` (Daten `foxtr2` + Panda `foxtr2p`).
- **Panda = Original-Bildfigur** aus `toonfin/panda/` (Posen, Mimik, sprechender Mund, Stimmungs-Gesten wie DeskShort v14).
  Vektor-Pandas (`PandaBust`, `PandaCute`) hat der Nutzer abgelehnt („hässlich, macht Angst“) → nicht mehr verwenden.
  Rig ohne Karten: `python3 tools/prep_remotion.py examples/fox_tr_karte_v2_panda.json` (`no_cards`, `card_in` = Zeitpunkte
  der Fox-Grafiken, `total`), FoxShort zeichnet ihn über `panda`-Prop (`style.rig: "raster"`), harte Schnitte 1,0/1,12×
  um die Bildmitte unten, Wort über dem Kopf folgt der Pose. Follow-Avatar = Kopf aus `selbstbewusst` (`assets/fox3d/avatar.png`).
- **Blender** (offizielles `bpy` 5.0.1 von PyPI in eigener venv, Cycles CPU + OIDN; apt-Blender 4.0 hat kein OIDN):
  `tools/blender/props.py card|coin OUT --frames N` (3D-Metallkarte 72 Frames / €-Münze 36 Frames, Alpha),
  `tools/blender/rooms.py shop|office|vault OUT.png` (Ton-Räume 1080×1920), `tools/blender/pack.py OUTDIR` →
  `assets/fox3d/` (wird von prep_fox nach `public/fox/3d` kopiert). `room` pro Beat, Raumwechsel = Wischschwenk + leiser Whoosh.
- **Hintergrund clean:** Raum stark weich gezeichnet (Blur 16) + weißer Schleier → ruhig, professionelle Tiefenschärfe.
- Karte ruht bei −16° (bei 0° liegt ein Softbox-Reflex wie ein Fleck auf der Karte).
- VoiceStudio (Branch festive-babbage): Standard-Modell OmniVoice ist CC-BY-NC (nicht kommerziell) → Chatterbox (MIT)
  bleibt. Der kopierte ffmpeg-Skill hat keine Skripte → FFmpeg direkt.
- **Info-Fokus ohne Panda** (Nutzer: „ohne den Panda, mehr Fokus auf die Infos“): Composition `FoxShort-foxtr2-info`
  (`style.info: true`) → `demo/fox_tr_karte_info_v2_30s.mp4`. Grafik groß in der Mitte (y≈770, Größe je Typ `INFO_K`,
  alles innerhalb x 145–935), Untertitel bei y≈1345, grüne Fortschrittslinie oben, gleicher Ton/Blender-Hintergrund.

## 3D-Stadt-News (Nutzer: Panda-News in cleaner 3D-Stadt wie New York, Kamera fliegt von Nachricht zu Nachricht,
## cleane Kamerafahrten, SFX, Alleinstellungsmerkmal)
- `demo/city_tr_karte_panda_30s.mp4`, Composition `CityShort-citytr` (`remotion/src/city/CityShort.tsx`).
- **Blender-Stadt** `tools/blender/city.py plan.json OUT --scale 60 --samples 5 --skip-holds` (EEVEE headless; braucht
  `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1` und `pillow` in der bpy-venv). Eigene Geometrie,
  per bmesh pro Material gebündelt (bpy.ops-Schleifen wären Stunden langsam): Boulevard 70 m (Fahrbahn, Mittelstreifen,
  Zebrastreifen, Bäume, Laternen, gelbe Taxis, Busse), Häuserzeilen mit Fensterraster (Brick-Texture), Wassertanks auf
  Dächern (NY-Gefühl), Skyline locker + Luftperspektive (`haze`), Spitzturm am Ende. ~5 s/Bild, Halte-Phasen nur jedes
  3. Bild (Remotion blendet die Nachbarn).
- **Keine Billboards** (Nutzer: „Billboards rausschmeißen“): `"billboards": false` im Plan (auch keine Werbetafeln als Deko).
  Stationen (`examples/city_tr_karte_plan.json`) = Kamerapunkte je Nachricht über der Straße; Kamera: Sturzflug-Intro,
  Flüge 0,9 s (ease-in-out + Bogen + leichtes Rollen, Motion Blur), Halten = langsamer Push-in + Slide, Outro steigt.
- **News über dem Panda, an die Kamera gekoppelt:** eine Milchglas-Karte „Panda News“ (820×640, Mitte y≈600, Kopfzeile mit
  Live-Punkt + Kapitel) mit der Fox-Grafik; fliegt beim Kameraflug in Flugrichtung raus (Unschärfe, leichte Drehung),
  kommt bei Ankunft von der Gegenseite federnd rein, neue Grafik an derselben Station = Wisch; beim Halten leichte Drift.
- **Panda = Original-Posenbilder** aus `toonfin/panda/` mit eigenem gezeichnetem Mund und Originalfarben – **kein
  synthetischer Lipsync-Mund** (Nutzer: „Panda mit dem hässlichen Mund raus“). Posen-Fahrplan `poses` im Config
  (`examples/city_tr_karte.json`), Kopfgröße normiert (`panda_head_r`), Hals bei y 1560. Bewegung: Intro von unten,
  Squash + Hüpfer beim Posenwechsel, Atmen, Wiegen, leichtes Mitwippen nach Stimm-Lautheit. Wort-Untertitel über dem Kopf.
- `python3 tools/prep_city.py examples/city_tr_karte.json` → Frames hochskaliert (Lanczos + Schärfen; bei neuem Render vorher
  `remotion/public/<name>/bg` löschen), Posenbilder, Grafik→Station-Zuordnung, Sound: Drohnen-Whoosh je Flug (Panorama in
  Flugrichtung), Sturzflug + Riser + Punch im Einstieg, leiser Luft-Swish beim Panel-Einflug, Pop nur bei neuer Grafik,
  Akzente (Münzen, Haken, Warnung, Glocke), leise Stadt-Atmo; Stimme nur Gain auf −15 LUFS.
- Kapitel-Leiste oben (Die Karte · Saveback · Die Regel · Wichtig) füllt sich grün (Retention), „Keine Anlageberatung“.
- **Master-Prompt „Panda News Studio“ (Nutzer, umgesetzt mit seinen Antworten: hell bleibt, keine Billboards,
  Original-Posen):** Shot-Katalog im Plan je Station: `flight` arc / crane (über die Dächer, dann hinab) / whip (0,5 s,
  Blick reißt mit) / through (tief durch die Straßenschlucht), `move` push / orbit (Grad) / truck / crane, `dolly_zoom
  [t0, t1, mm]` bei Schock-Momenten (Brennweite animiert, Abstand wächst mit), Outro = Pull-back über die Skyline.
  Keine zwei gleichen Fahrten hintereinander. Art-déco-Kronen auf hohen Türmen.
  Broadcast-Grafik (Config): `brand` (Opener „PANDA NEWS“ im Drohnenflug, danach LIVE-Badge + Marke oben),
  `lower_third` (Bauchbinde über dem Oberkörper, y 1600), `ticker` (Kennzahlen nur aus dem Skript, Band bei y 1736),
  Kapitel-Stinger (grünes Diagonal-Band während des Flugs zum neuen Kapitel, Swish + Impact), `push` (langsamer
  Push-in auf den Panda bei wichtigen Aussagen), `outro` (Pflicht-Karte „Keine Anlageberatung – über ein Like freue ich
  mich trotzdem“ nach der Stimme). Sound zusätzlich: Whoosh je Flugart (Crane tief/lang, Whip kurz/hell), Down-Tone bei
  Verlust, UI-Klicks, dezentes News-Musikbett (`music`, Sidechain −7 dB unter der Stimme), Mix per Gain auf −14 LUFS.
  `shotlist` = automatisch erzeugte Shotliste (Kamera, Sound-Cues, Satz → Pose/Mimik/Geste) als Vorlage.

## Gelenk-Panda in der weißen Linien-Welt (Nutzer: „dieses Video 1zu1 nur mit meinem Panda, auch die Bewegungen“)
- `demo/quanten_panda_gelenk.mp4`, Composition `QuantShort`, eigener schlanker Einstieg `remotion/src/puppet/index.tsx`.
  Von der Vorlage übernommen: Aufbau, Takt, Kamera, Grafik-Arten, Gesten. Eigen: Text, Stimme (Klon), Zeichnungen, Marke
  (keine fremde Figur, kein Foto einer echten Person, kein fremder Ton).
- **Gelenk-Panda** (`tools/panda_puppet.py` → `assets/puppet/`, `remotion/src/puppet/PandaPuppet.tsx`): Kopf, Rumpf, Beine und
  vier Hände sind Ausschnitte der Originalbilder, die Ärmel werden gezeichnet (Schulter → Ellbogen → Handgelenk).
  Fünf **original gezeichnete Münder** (zu/klein/mittel/groß/oh aus 5 Posen), je 9 Kopfdrehungen, Lider max. 55 %.
  Neue Geste = eine Zeile in `GEST` (Winkel a1 Oberarm, a2 Unterarm: 0 = außen, −90 = oben; Hand `finger|offen|faust|zeig`).
  Prüfbild aller Gesten: Composition `PuppetTest`. Kopf liegt immer über dem Kragen → keine Lücke möglich.
- **Räume aus Blender** (`tools/blender/linerooms.py`, 10 Stationen, Kamerabahn in `linecam.py`): Blender baut die Welt und
  exportiert sie (`--export` → `world.npz`), `tools/linerender.py` (pip `moderngl`) rendert 2400 Bilder in ~9 min (4 Prozesse) statt ~3 h.
  Der Panda steht mit derselben Kamera im Raum (Größe + Fußpunkt aus `linecam.panda`), läuft bei Kameraflügen.
  Goldener Kryostat: `tools/blender/kryostat.py` (Cycles, 20 Bilder → `assets/quant/kryo/`).
- Ablauf: Skript → Stimmklon → `python3 tools/prep_quant.py examples/quanten.json` (Orte als `Satz:Wort`; Stationen, Ereignisse,
  Gesten) → `linerooms.py plan.json W --export` → `linerender.py W/world.npz plan.json remotion/public/quant/bg` →
  `npx remotion render src/puppet/index.tsx QuantShort …`. Kontaktbogen schnell: `node remotion/sheet.cjs`.
- Zwei Textdateien: `quanten_script.txt` (Lautschrift für die Stimme) und `quanten_anzeige.txt` (richtige Schreibweise).
- Layout: Datum oben, Grafik y 200–835, Quellenzeile y 856, gelbes Comic-Wort (Bangers, OFL) y ≈ 960, Panda darunter.

## Panda-Schauspieler in farbigen 3D-Orten (Nutzer: Hintergründe wie die 2 Referenz-Videos, „nicht generische Bewegungen“,
## neue Mimik/Gestik/Zeichen, Panda handelt zum Skript)
- `demo/quanten_panda_v2.mp4`, Composition `QuantShort`, Config `examples/quanten_v2.json` (gleiche Stimme/Fakten wie v1).
- **Aus den Referenzen gelernt:** pro Aussage ein eigener, erkennbarer Ort mit eigener Farbwelt + Himmel; immer bewegt sich etwas;
  dünne dunkle Konturen, flache Farben, Bodenschatten; heller Schleier hinter den Grafiken; Figur steht fest auf den Füßen, verlagert
  Gewicht, macht Schritte, hält Requisiten, reagiert auf die Grafik; Einflug durch einen Ring.
- **Orte** `tools/blender/worlds.py` (bpy, 12 Orte: labor, rechen, kosmos, zentrale, galerie, fabrik, boerse, labor2 = Marktplatz,
  kuppel, tresor, achterbahn, buehne). Bausteine in `Room` (box, cyl, sph, torus, gear, clock, flag, tree, cloud, text, kryo …),
  Bewegung per `with r.part(("spin"|"swing"|"bob"|"loop"|"puff"|"blink"|"turnto"|"jet"|…))`. Neuer Ort = eine `@room`-Funktion +
  Eintrag in `linecam.SPOT/HOLD`. Seitliche lebendige Dinge bei |x| 2,3–4 / y 2–8, Mitte (|x| < 2, y < 8) frei für den Panda.
  Render `tools/worldrender.py WELT plan.json remotion/public/quant/bg` (4 Prozesse, ~12 min; `--still raum:sek` zum Prüfen).
- **Rig** `tools/panda_actor.py` → `assets/actor/` + `remotion/src/puppet/PandaActor.tsx`: Kopf aus dem Originalbild in Schichten
  (Ohren federn nach, Brauen, Blickrichtung, 7 original gezeichnete Münder inkl. traurig/ernst, 21 Drehungen × 5 Neigungen), Beine mit
  Knie, Handschuhe mit einzeln steuerbaren Fingern (`SIGN` in acting.ts: eins … fünf, OK, Daumen, Geld reiben, greifen …).
  Hände nie vor die Augen (`ARM`: wange/kopf/mund liegen außen). Prüfbild: `src/puppet/test.tsx` (`ActorTest`).
- **Bewegung** `acting.ts` simuliert das ganze Video: jeder Kanal federt mit eigener Frequenz (Körper träge, Hände schnell), Füße bleiben
  stehen und machen echte Schritte, Sprünge mit Ausholen/Abfedern, Blick springt kurz zur neuen Grafik.
- **Regiebuch** `quantActs.tsx`: jede Handlung hängt an einem Wort (`k("4:Chip", 0.25, {...})`), nie nur „Geste“, sondern Handlung mit
  Requisit: Chip hochhalten, Uhr + wachsender Bart, Blatt vorlesen, Glocke, Bauhelm, Fähnchen, Haken zieht hoch, Geld fliegt raus,
  Achterbahnwagen, Kaugummi platzt, Folgen-Knopf antippen, auf „Laufenden“ laufen. Leise eigene Geräusche dazu (`foley` in prep_quant.py).
- Ablauf: `prep_quant.py examples/quanten_v2.json` → `worlds.py W` → `worldrender.py` → Remotion wie v1.

## Story-Stil mit Originalton (Nutzer: eigenes Video umbauen, Panda nicht dauernd im Bild, echtere Bewegungen, schönere SFX) – aktueller Stand
- `demo/kipp_turm_panda.mp4`, Composition `KippShort`, Config `examples/kipp.json`, Wortzeiten `examples/kipp_words.json`.
  Ton = Aufnahme des Nutzers inkl. seiner Effekte (nur Gain −15 LUFS + Spitzen-Limiter). Pops, die schon in der Aufnahme sind,
  stehen in `baked` → dort setzt der Mix keinen zweiten Pop.
- **Szenenwechsel ohne Panda:** erst schwenkt die Kamera (`enter`: hoch / schwenk± / rein / staub), der Ort baut sich auf, dann läuft
  der Panda ins Bild (oder taucht hinter dem Tisch auf). Szenen, in denen die Info zählt, sind ganz ohne Panda (`"panda": null`:
  Dominoreihe, Häuserberg, Geldstapel). `SHOW` in kippActs.tsx = Zeiten, in denen er zu sehen ist.
- **Kamera** `tools/blender/storycam.py` (Keys pro Ort in `cam`, Zeiten als Ereignis-Text wie `"zug-0.7"`), **Orte**
  `tools/blender/worlds2.py W` (12 Orte, ~10 s; Turm-Einsturz mit Bullet-Physik → `phys.npz`), **Render** `tools/storyrender.py W plan.json bg
  --frames a:b --step 4` (4 Prozesse; `--at sek,sek` = Standbilder). Aufbau-Bewegungen als Teile: auf, ab, domino, kipp, weg, stempel, phys …
- **Panda** (`acting.ts`, optionale Felder `alive`, `walks`, `resets`; ältere Shorts bleiben unverändert): echter Gang mit stehenden Füßen,
  Ausholen vor jeder Geste, unregelmäßiges Atmen/Wippen, Finger spielen, Handgelenk zieht nach. Er fasst Dinge an: Stein ziehen,
  Knopf drücken, Paket stempeln, am Ballon hängen, Kugel ziehen (Hand auf den Punkt in der 3D-Welt legen, im Standbild prüfen).
- **Ton** `tools/prep_story.py cfg.json` + `tools/storysfx.py` (alles synthetisch): Zahl = weicher Pop (`blase`), Karte = Pop, Kamerafahrt =
  leiser Whoosh, Handlungen eigene Geräusche (Holz, Stempel, Presse, Münze, Schritte, Einsturz, Rückspulen). `fx_gain` = Gesamtpegel.
- **Grafiken** `kippGraphics.tsx`: höchstens 1–2 große Aussagen je Szene; Beschriftungen, wo möglich, als 3D-Text im Ort oder am Anker
  (`anker`). `cap`/`capx`/`caps` = Platz des gelben Worts, `veil` = Stärke des hellen Schleiers pro Ort. Szenarien als solche kennzeichnen.

### Zweites Video im Story-Stil: Türkei-Skandal (Nutzer: „genau dieser Style“, Einstieg immer sehr visuell und catchy)
- `demo/tuerkei_skandal_panda.mp4`, Composition `TuerkeiShort`, Config `examples/tuerkei.json` (Quellen im Feld `quellen`), Orte
  `tools/blender/worlds3.py W` (13 Orte), Regie `tuerkeiActs.tsx`, Grafiken `tuerkeiGraphics.tsx`, Partitur `storysfx.score_tuerkei`.
- **Einstieg-Regel** (Nutzer: Flagge allein bildfüllend war „nicht catchy genug“): Bild 0 zeigt schon alles auf einmal – großes Gebäude zum Thema
  (Parlament, Riesenflagge auf dem Dach), **Panda groß unten davor**, Schlagzeile mit dem stärksten Wort („KORRUPTIONSSKANDAL“), etwas fliegt durchs
  Bild (Geldscheine). Nach ~1 s fliegt die Kamera **über den Panda hinweg** nach oben (er schaut hoch und duckt sich), Geldtreppe kracht herunter
  (20 Bündel = 20 Mrd. $), auf das Schlüsselwort springt die Tür auf und Geld schießt heraus, dann durch die Tür in die nächste Szene.
- **Neues Video in diesem Stil:** `StoryShort.tsx` (`story({name, data, program, show, base, props, Signs, Graphics})`) enthält Bild, Untertitel, Panda,
  Schatten, Datum. Neu schreiben nur: Orte (worldsN.py), Config, Regiebuch, Grafiken, `score_<name>` (Config-Feld `score`).
- **Zahlen als zählbare Dinge zeigen:** 1 Stufe / 1 Barren = 1 Mrd. $, 678 Figuren = 678 Verdächtige, davon 140 rot hinter Gittern.
- **Vorwürfe gegen echte Personen:** neutrale Silhouette, „Vorwurf“ und „bestreitet“ gleich groß zeigen, Flagge immer respektvoll (nie beschädigt).
- Wehende Flächen (`wave`) in Höhe **und** Breite unterteilen, sonst reißt das Motiv auf; Shader gibt ihnen Falten-Licht.
- **Panda immer im Hook (Nutzer, 29.12.2026, immer: „genauso wie jetzt“):** In jedem Video ist der Panda ab Bild 0 groß und mit Gesicht zu sehen, und **ihm** passiert in den ersten 0,2 s etwas Überraschendes zum Thema (Vorbild `demo/schnee_panda.mp4`: Schneeladung fällt auf seinen Kopf). Der erste Clip ist der stärkste des ganzen Videos: ein Motiv, ein Ereignis, Schlüsselzahl oder Gegenstand direkt neben ihm, ohne Ton verständlich, macht neugierig. Danach reagiert er sichtbar (schüttelt sich, Mimik) und bezieht den Zuschauer ein (Finger, Blick), Rückfahrt in zwei Stufen. Er bleibt den ganzen Hook über im Bild. Den Einstieg zuerst bauen, Bild für Bild prüfen und dem Nutzer vorab zeigen.
- **Stimme zuerst (Nutzer, 29.12.2026, immer):** „meine Stimme das Hauptding, Soundeffekte nur als Begleitmittel“. Die Stimme bleibt 1:1 (`"original": true`), Effekte im Plan mit `"fx_gain": 1.9` und `"ducken": 0.62`, `"abstand": 27, "abstand_leise": 10` (zweiter Wert schützt leise Endlaute wie „-st“) (unter jedem Wort mindestens so viele dB leiser als die Stimme; Effekte weichen aus, solange gesprochen wird; gemessen rund 7 dB leiser als im Tank-Video). `prep_story.py` meldet den Abstand „Effekte … dB zur Mischung“: Ziel −32 bis −36, auch an Szenenwechseln (Whooshs dürfen leise Wortenden nicht zudecken; Gegenprobe: Mischung mitschreiben lassen, sie muss dasselbe ergeben wie die reine Stimme).
- **Sound-Regel (Nutzer: dumpfe Geräusche weg, kein „Miau“-Knarzen, am Anfang höchstens 1–2 Whooshs):** in neuen Partituren nur weiche Pops (`blase`), Schimmer,
  Münzen, helle leise Klicks und Whooshs ab 420 Hz. **Nicht mehr** verwenden: `knarz`, `kugel`, `krach`, `presse`, `hopp`, `stempel`, `schritt`, `knopf`, tiefes `holz`.
  Stempel-Grafiken bekommen einen Pop. Nur Ton geändert → Bildspur kopieren (`ffmpeg -c:v copy`), nicht neu rendern.

### So bleibt es (Nutzer ausdrücklich: „speichere dir das genauso ab, dass das genauso weitergemacht werden soll“)
- **Panda-Charakter unverändert:** Original-Look, Anzug, Mimik und Gestik aus `PandaActor`; er handelt zum Text und nicht dekorativ.
- **Jeder Szenenwechsel bekommt eine andere Kamerafahrt** (hoch / schwenk+ / schwenk− / rein im Wechsel, nie zweimal dieselbe hintereinander); Kamera zuerst,
  Ort baut sich auf, dann kommt der Panda. In jeder Szene bewegt sich die Kamera weiter und **zoomt auf das Schlüsselwort**, danach leicht zurück.
- **Immer flüssig, guter Flow, gutes Tempo:** keine harten Schnitte, kein Stillstand, neue Bildidee etwa alle 3–5 s, Wortpausen im Klon höchstens ~0,26 s.
- **Skript** (wenn wir es schreiben): Aufreger im ersten Satz → „betrifft dich“ → Alltagsvergleich → Fakten als Geschichte mit Auflösung → Gegenseite
  („Klar: …“) → was heißt das für dich → Frage für die Kommentare. Kurze Sätze, jeder versteht es, 40–65 s je nach Thema.
- **Einstieg catchy** (Einstieg-Regel oben) und Sound-Regel oben gelten immer.
- **Stimme:** Der Nutzer liefert ab jetzt immer seine eigene Aufnahme. Klon nur, wenn er es ausdrücklich will. **Klang nie bearbeiten:**
  Die Mikrofonklang-Fassung (EQ, Kompressor, ergänzte Höhen) fand er „extrem schlimm“ (23.12.2026). `"original": true` in der Config = Spur 1:1, kein Pegel, kein Limiter.
- **Ton startet sofort:** Das erste Wort kommt in der ersten Millisekunde. Stille vorn abschneiden (Wortzeiten mitschieben, `prep_story.py` meldet den Beginn),
  Mund bewegt sich ab Bild 0, kein Effekt vor oder auf den ersten Worten.
- **Werkzeug:** `tools/story.sh NAME COMPOSITION worldsN.py welt|ton|check|bg|video` macht alle Schritte (Erklärung im Dateikopf).

### Drittes Video im Story-Stil: KI-Geldkreislauf (eigenes Skript, geklonte Nutzerstimme auf seinen Wunsch)
- `demo/ki_geldkreislauf_panda.mp4`, Composition `KreislaufShort`, Config `examples/kreislauf.json` (Quellen im Feld `quellen`), Orte `tools/blender/worlds4.py W`
  (15 Orte), Regie `kreislaufActs.tsx`, Grafiken `kreislaufGraphics.tsx`, Partitur `score_kreislauf`.
- **Stimmklon** `tools/clone_story.py` (Chatterbox, lokal): Text phonetisch in `examples/<name>_script.txt` (eine Zeile = ein Satz), Anzeige in
  `<name>_anzeige.txt` (`Anzeige=gesprochen`, `_` = Leerzeichen gesprochen, `~` = Leerzeichen in der Anzeige). Beste Referenz = Kipp-Turm-Aufnahme.
  3 Fassungen je Satz, `tools/clone_pick.py` lässt Whisper mitlesen und nimmt die klarste und ähnlichste; undeutliche Sätze umformulieren statt nur neu würfeln
  („Fairerweise“ → „Klar“, „ETF“ → „E Te Eff“, „Cent“ → „Zent“). Keine Klang-Nachbearbeitung, nur Tempo und Pegel.
- **Zählbare Zahlen:** 30 Bündel = 30 Mrd. $, 300 Schränke = 300 Mrd. $, 100 Würfel = MSCI World, davon 5 Nvidia. Kritik als „Kritiker sagen“, Annahmen als „Szenario“.

### Tagesnews-Format im Story-Stil (Nutzer, 23.12.2026: „News-Channel mit dem Panda, das ist heute passiert“, eigene Aufnahme)
- `demo/tagesnews_2312_panda.mp4`, Composition `News2312Short`, Config `examples/news2312.json` (Quellen im Feld `quellen`), Orte `tools/blender/worlds5.py`,
  Regie `news2312Acts.tsx`, Grafiken `news2312Graphics.tsx`, Partitur `score_news2312`. 5 Themen, 12 Orte, 47,5 s.
- **Fester Rahmen:** Einstieg „DAS WAR HEUTE“ mit Weltkugel und Inseln der wichtigsten Themen (Panda groß davor, Kamera fliegt über ihn zu den Inseln) →
  je Thema 1–3 Orte → oben **Themenzähler** (5 Felder, das aktive wächst und trägt den Namen, je Thema eine Farbe) → Schluss mit Frage „Und du?“.
- **Sammlung in `worlds5.py` wiederverwenden** statt neu bauen: `fassade` (Rahmen, Sims, Spiegelung, Gesims, Dach), `kapitol`, `brandenburger`, `fernsehturm`,
  `kirche` (Kiew), `saloon`, `taxi`, `handy`, `regiestuhl`, `hut`, `kanone`, `taube`, `rakete`, `rauchsaeule`, `schneefall`, `insel`.
- **Weiche Übergänge:** `"weich": true` in der Config = kurze Schwenks ohne leeren Himmel, längere Mischung; neuer Auftritt `tief`. **Boten** (`Bote`, `Ring` in den
  Grafiken) tragen den Blick über den Schnitt: Taube, Hut, Filmrolle, Chip, Gesetzesblatt, Reifen, Herzen.
- **Panda:** `lead: true` im Programm = Augen und Kopf sind vor der Geste am Ziel, Gewicht geht vor dem ersten Schritt aufs Standbein, nach dem Gehen weich auslaufen.
- **Ernste Themen:** keine Explosionen, keine Opferbilder, kein lächelnder Panda (`mood: "ernst"`, `mouth: "traurig"`), fast keine Geräusche. Verstorbene nie als Porträt,
  sondern über Gegenstände (leerer Regiestuhl, Hut, Rose).
- **Jede Aussage der Aufnahme vor dem Bauen prüfen.** Stimmt eine Zahl nicht, zeigt das Bild die richtige, der Untertitel lässt die falsche Stelle weg, und der
  Nutzer erfährt es in der Antwort (hier „mehr als hunderte Filme“ → „über 60 Rollen, Regie bei über 40 Filmen“).
- Drehsinn im Weltrenderer: `kipp`/`rollen` um y positiv = gegen den Uhrzeigersinn, `tilt` um y positiv = im Uhrzeigersinn.

### Zweiter Kanal „Panda investiert Talks“ (Nutzer, 24.12.2026; Name von ihm vorgeschlagen)
- Themen: Geld, KI, Aktien. Gleicher Animationsstil, aber „realer“. Ein Thema je Video, rund 45 s.
- **Ablauf:** Beitrag oder Thema vom Nutzer → jede Aussage prüfen → Skript → er spricht es ein → Video mit Originalstimme.
- **Skript immer auch als kleine Datei schicken** (ausdrücklicher Wunsch): `skripte/JJJJ-MM-TT_thema.md` → `python3 tools/skript_pdf.py …` → PDF senden.
- **Erstes Video „Bargeld“** (24.12.2026, 39,5 s): `examples/bargeld.json`, `tools/blender/worlds6.py`, `bargeldActs/Graphics/Short.tsx`, `score_bargeld` → `demo/bargeld_panda.mp4`.
  Vorlage für weitere Talks-Videos: Kanal-Schild `Kanal` unter dem Datum, kein Themenzähler, rund 9 Orte, Schlussfrage im Bild (rund 1 s nach dem letzten Wort).
- **Aufnahme:** nur die Tonspur nutzen, Stille vorn und hinten abschneiden, Klang unverändert. Gebaut wird nach dem **gesprochenen** Text, nicht nach dem Skript.
- **Weiche Schatten:** `"schatten": "weich"` in der Konfiguration (`worldrender.py`, Maske mit Entfernung verwischt). Ältere Videos bleiben ohne das Feld unverändert.
- **Ruhiger und realistischer** (Nutzerwunsch nach Fassung 1, gilt für Talks): `"ruhig": true` (längere Kamerafahrten mit kleineren Wegen, weichere Überblendung, langsamerer Aufbau) und `"licht": "echt"` (stufenloses Licht, dünne Konturen). Ältere Videos bleiben ohne die Felder gleich.
  Menschen über `mensch(...)` statt Spielfiguren, Handy über `iphone(...)` mit echter App-Ansicht (kein Logo), Scheine mit Wert und Farbe. Whooshs bleiben, sonst nur ein weicher Ton je Hauptaussage.
- **Zweites Talks-Video „Mehrwertsteuer“** (24.12.2026, 32 s): `examples/mwst.json`, `tools/blender/worlds7.py`, `mwstActs/Graphics/Short.tsx`, `score_mwst` → `demo/mehrwertsteuer_panda.mp4`.
  Nur 6 Orte, dafür rund 5 s je Ort mit zwei Bildideen (ruhiger). Gemeinsame Grafikbausteine (`Big, Stamp, Q, Kanal, Bote, Note`) kommen aus `bargeldGraphics.tsx`.
- **Einstieg muss sofort knallen (Nutzer, 24.12.2026: „sonst ist es für die Zuschauer zu langweilig“):** ab Bild 0 bewegt sich die Kamera, nie ein stehendes Bild; in der ersten Sekunde passiert etwas (hier: Risse bei „Merz“), bis etwa Sekunde 2 das große Ereignis; ohne Ton verständlich; Titel höchstens ein bis zwei Wörter, groß („WORTBRUCH?“). Prüfen: Standbilder 0 / 0,2 / 0,5 / 0,8 / 1,0 / 1,5 / 2,0.
  Mittel der Wahl sind **kleine Zooms auf die wichtigen Wörter** (JSON `"zoom": [x, y, [["wort-0.05", 1.11, 0.3], …]]`, je 5–6 % mehr, Panda bekommt mit jedem Zoom eine neue Geste; der erste startet in Bild 0, danach alle 0,4–0,7 s einer). Eine Abrissbirne war dem Nutzer zu viel (gebaut und verworfen).
  Weitere Bausteine: `brocken()` (Splitter fliegen an der Kamera vorbei), JSON `"stoss": [["wort-0.03", Grad]]` (Kameraruck, Panda geht mit), `"schlieren": [[von, bis, Zwischenbilder]]` (Unschärfe schneller Dinge), Klang `krume` (helles Bröseln, nie dumpf).
- **Kein Auslauf am Ende (Nutzer, 24.12.2026, immer):** Mit dem letzten Wort endet auch das Video: `"tail": 0` (Standard). Der Aufruf („Schreib’s in die Kommentare“) kommt deshalb schon mit dem ersten Wort des Schlusssatzes; Kamera und Panda bewegen sich bis zum letzten Bild.
- **Sätze immer vollständig (Nutzer, 29.12.2026, geht vor „lückenlos“):** Wortenden und Satzenden dürfen nie angeschnitten sein („lebst“, „Bergen“, „vorsichtig“). Zuerst die Aufnahme **ungeschnitten** nehmen und nur Stille vorn und hinten entfernen; seine Aufnahmen sind meist schon knapp. Nur echte Pausen ab 180 ms auf 120 ms kürzen: `python3 tools/pausen.py EIN.wav AUS.wav` (schneidet nur in echter Stille und meldet jeden Schnitt). Die alte Fassung (feste Grenze −34 dB, höchstens 70 ms) schnitt 27-mal mitten in Wörter und klang dadurch unsauber: nie wieder so. Klang bleibt 1:1, danach neu mitschreiben und die Satzenden einzeln prüfen.
- **Sätze direkt hintereinander, trotzdem jedes Wort ganz (Nutzer, 29.12.2026, gilt für jedes Video):** An Satzenden und Szenenwechseln darf keine Stille stehen. Nicht schneiden, sondern überlagern: `python3 tools/naht.py EIN.wav AUS.wav --naht ZEIT:MS,… --ende SEK --worte EIN.json AUS.json` schiebt den nächsten Satz ins Ausklingen des letzten Wortes (Beispiel Schnee: nach „lebst“ 160 ms, „gleich“ 80, „Regen“ 145, „vorsichtig“ 60). Naht nur an echten Satzgrenzen, der neue Satz setzt erst ein, wenn der letzte Laut (-st, -ch, -n) gesprochen ist. Danach reine Stimme und Mischung mitschreiben lassen und vergleichen.
- **Neue Bewegungen** in `storyrender.py`: `dreh` (weiche Drehung), `druck` (zusammenpressen), `an` (ab Ereignis sichtbar), `strom`.
- **Nutzer-Rückmeldung 24.12.2026:** Text muss immer mit sichtbarem Abstand **im Kasten** sitzen (sonst Kasten weglassen); ein **Zeiger endet genau in der Mitte** des gemeinten Feldes, das Feld leuchtet dabei auf; Zerbrechen muss **realistisch** aussehen.
  Ton immer mit 320k AAC (256k machte einen Ausreißer im ersten Wort): nach dem Export Spitze gegen `audio.wav` prüfen.
  Vorlage `versprechen()` + `simulate()` in `worlds7.py`: unregelmäßige Scherben (Voronoi, am Einschlag klein), Schrift bricht mit, Risse als zusammenhängende Äste vom Einschlag nach außen, Fall aus der Blender-Physik, Splitter (`splitter`) und weicher Staub (`Staub` in `mwstGraphics.tsx`), ein paar Brocken bleiben liegen.
- **TikTok-Safezone (Pflicht ab 24.12.2026, für jedes neue Video), nach dem Bildschirmfoto des Nutzers mit rotem Rahmen – vom Nutzer endgültig so gewählt** (die strengere Vorlage für Werbeanzeigen, 240/660/120 und rechts 300, wurde gebaut und verworfen, alles wird dort kleiner): Titel, Zahlen, Panda und Untertitel liegen bei 1080×1920 in **x 70–1020, y 210–765** und darunter **x 70–876, y 765–1670** (rechts Profilbild, Herz, Kommentare; oben Suche; unten Name und Text).
  Umrechnung vom Handybild (1080×2340): Video = (x + 6,5; y − 102) / 1,012. Im gesperrten Rand nur Himmel, Wand, Boden, Kulisse.
  In der JSON `"safe": [0.82, 496, 874]` (Maßstab, Bildmitte): Welt und Panda rücken gemeinsam in die Zone, Untertitel `cap: [476, 1640, 800]` stehen frei unter den Füßen, Grafiken über die Gruppe mit `GK` in `mwstGraphics.tsx`. Kontrolle nach `check`: `python3 tools/safezone.py AUS.png $W/st/s_*.jpeg` (rot = verdeckt, Kreise = Knöpfe).
  Datum, „Keine Anlageberatung“ und Name **nur noch winzig oben links in einer Zeile** (macht `StoryShort` mit `safe` von selbst), kein großer Kanal-Balken mehr.
- **Cyberangriff zeigen** (Nutzer: Käfer waren nicht verständlich): `angriff(r, Y)` in `worlds6.py` – Hacker im Kapuzenpulli vor drei Schirmen, Datenströme aus 0 und 1, Schutzschild bricht, Fenster „SYSTEM OFFLINE“. Sinnbilder müssen sofort das Thema zeigen, nicht um die Ecke.
- **Europakarte:** `ringe()`/`ORT(lon, lat)` in `worlds6.py`; braucht das npm-Paket `world-atlas@2` entpackt in `/tmp/claude-0/geo/package` (oder `$GEO`). Umrisse: Natural Earth.
- **Kino-Licht (Nutzer, 25.12.2026: „noch cinematischer“):** `"licht": "kino"` in der JSON → `tools/kino.py`: Sonne mit langen Schatten, Umgebungslicht, Tiefenschärfe, leichter Dunst, Lichtstrahlen, Lichtschein, Filmkurve; bleibt hell und clean.
  Je Ort im `@room`: `boden` (Spiegelung 0…1), `strahl` (Lichtstrahlen 0…1), `dunst` (höchstens 0,1, sonst wirkt es verwaschen). Je Station `"fokus": [[Zeit|"wort", Tiefe y, Unschärfe 0…1], …]`: Hintergrund weich, bei vorkommendem Panda Schärfe zu ihm ziehen. Panda-Schatten passt sich der Sonne an (StoryShort).
  Rendern rund 2 s je Bild und Kern (45 s Video ≈ 10–15 min), deshalb erst Standbilder in Originalgröße prüfen.
- **Realistische Tiere:** `tools/blender/vogel.py` → `taube(r, x, y, z, k, flug=…)`: Körper mit echten Maßen, Federn als Material (`gitter(...)` mit `off = (u, v, Art)`: 1 Deckfeder + Schiller, 2 Schwungfeder, 4 Auge), Lider (`lid`), Kopfrucken (`ruck`), Flügelhand schwingt nach. Von hinten fliegend: Nase hoch und `fw` negativ, sonst sieht man nur eine Kugel. Dreiviertel-Ansicht wirkt am echtesten.
- **Eigener Einstieg je Video:** `remotion/src/puppet/entry_NAME.tsx` (nimmt `story.sh` von selbst), damit ein neuer Rechner nicht die Daten aller alten Videos braucht.
- **Pakete immer prüfen (Nutzer, 25.12.2026):** nur kostenlos und aus offiziellen Quellen (PyPI, npm, apt), Prüfsumme und bekannte Lücken ansehen (`pip-audit`, `npm audit`), dem Nutzer ehrlich sagen, was geprüft wurde.
  Neuer Rechner: `apt-get update; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1`; `pip install scipy moderngl soundfile opencv-python-headless`; Blender: eigene Umgebung `/tmp/claude-0/bpyenv` mit `bpy`; `cd remotion && npm ci`.
- **Flächen von vorn:** Punkte über `vorn([...])` ordnen, sonst wird Weiß grau schattiert (Haken, Kreuz, Schild).

- **Kuba-Storyboard (28.12.2026):** `tools/blender/worlds10.py` (neu: `jet`, `kubaflagge`, `seedrohne`, `tanker`, `werft`, `palme`; braucht `GEO=…/world-atlas` für die Karte), `examples/kuba.json`, `entry_kuba.tsx`. Ohne Aufnahme: Wortzeiten schätzen (rund 17 Zeichen je Sekunde), `prep_story.py … --ohne-ton`, `audio.wav` als Platzhalter, dann `story.sh … check`. Nach der Aufnahme nur Wortzeiten und Stimme tauschen, `score_kuba` in `storysfx.py` ergänzen. Politische Themen: Rauch statt Explosion, keine Opferbilder, Regierungsangaben immer als solche beschriften, vor dem Rendern Fakten neu prüfen.
- **Kuba-Angriff, reine News (28.12.2026, `demo/kuba_angriff_panda.mp4`):** Aufnahme des Nutzers ohne den Börsenteil; `examples/kubanews.json`, `tools/blender/worlds11.py` (übernimmt Orte aus worlds10; neu: `post` Handy mit eigenem Beitrag ohne Logo/Porträt, `naehe` Maßband, `schiffe`, `kontert`, `kreml`, `drohung`, `ende`; Bausteine `rakete`, `kriegsschiff`). Regierungsangaben immer mit Schild („laut Trump“, „sagt die Regierung Kubas“).
- **Rauschen im Hintergrund:** `pausen.py` misst das Grundrauschen selbst und schützt S-, Sch- und F-Laute. Mitlaufende Bildschirmaufnahmen des Nutzers nie zeigen (Depot sichtbar), nur den Ton nehmen.

### AKTUELLER STIL, gilt für alle neuen Videos: weiße Bühne + echte Gegenstände (Nutzer, 30.12.2026)
Wunsch wörtlich: „diesen realistischen Style behalten, aber … diese weiße, cleane Umgebung … nur mit geilen echten Visualisierungen, damit das einen cleanen, gleichen Look hat in jedem Video, nur mit anderen Themen“. Der Panda bleibt der Moderator, unverändert.
- **Umgebung immer gleich:** `tools/blender/weiss.py` → `buehne(mass)`: heller Boden mit feinen Fliesen, läuft ins Weiß, weiche Schatten; oder `buehne(pult=y)`: weißes Pult mit dunkler Hinterkante. **Keine Straßen, Zimmer, Küchen, Himmel, Städte, Nacht, Regen.** Orte werden durch Dinge erklärt, die frei auf der Bühne stehen (Theke, Regal, Schranke, Steintafel).
- **Gegenstände fotorealistisch und groß**, ein Hauptmotiv je Bild, kräftige Farben gegen das Weiß. Weiße Dinge einfärben oder dunkel unterlegen (Kissen hellblau, Papier auf dunkler Unterlage), sonst gehen sie unter.
- **Panda** meist als ganze Figur vorn links oder rechts, mit Schatten; am Pult oder hinter großen Dingen mit `vorn`. Der Boden verdeckt ihn nie. Seine Füße müssen tiefer im Bild stehen als die Dinge, vor denen er steht, und höher als die, hinter denen er steht.
- **Schrift:** Titel dunkel (#12151B), Schlüsselwort weiß im roten, blauen oder grünen Feld; Untertitel weiß/gelb mit dicker dunkler Kontur. Im Board: `brett(…, datum, true)` und `board.sh … hell`.
- **Bilder aus dem Gesamtzusammenhang, nie wortwörtlich (Nutzer, 30.12.2026: „nicht nur wortwörtlich das zu machen, was gerade gesagt wird …, sondern der Gesamtkontext muss passend sein“).** Vor jedem Storyboard:
  1. In einem Satz aufschreiben, worum es im ganzen Video geht und in welcher Welt es spielt (Steuer: Depot, Bescheid, Kontostand).
  2. Zwei bis vier Dinge aus dieser Welt wählen, die das ganze Video tragen und sich verändern (Bescheid 527 € → 0 €; roter Balken → durchsichtig → kleiner).
  3. Je Satz fragen: „Was passiert hier wirklich mit dem Geld oder der Sache?“ und genau das zeigen, nicht das Bildwort. „Sperre“ ist keine Schranke, „vortragen“ kein Regal, „unterm Strich“ keine Waage, „Haken“ kein Haken.
  4. Probe: Würde man ohne Ton erkennen, dass die Szene zu diesem Video gehört? Sonst neu.
  5. Das Ende greift den Anfang auf. Ein Bildwort nur zeigen, wenn es Teil der erzählten Geschichte ist (Kopfkissen im Burger-Video).
  Bausteine dafür: `chart.nulllinie`, `chart.geist` (zählt nicht oder ist verrechnet), `real.telefon` mit eigener Depot-App (`handy()` in `bilder_steuer.py`), `bescheid()`.
- **Geld, Aktien, Steuern immer auch als Chart (Nutzer, 30.12.2026: „Aktienchart … mit diesen grünen und roten Balken“, „professioneller“):** `tools/blender/chart.py` → `kerzen` (Kurs), `linien` (Hilfslinien mit Werten rechts), `balken` (Steuer- oder Kostenrechnung als Treppe). Grün = Gewinn, Rot = Verlust, Blau = neutral. Endwert als Marke `Kurs` aus `BurgerBoard.tsx`. **Echte Kurse nur mit geprüften Werten und ohne Dochte** (Hoch und Tief wären erfunden), erfundene Verläufe immer mit „Beispielkurs“ beschriften. Der Panda steht vor oder unter dem Chart, nie dahinter. Kein Kassenbon, wenn ein Balkenchart die Rechnung zeigen kann.
- **Balken immer sauber (Nutzer, 01.01.2027: „Balkenanimation noch ein bisschen cleaner“):** Bausteine in `film_steuer.py`: `grund()` (Boden ohne Linien, weiches hohes Licht), `klar`/`bk` (matte Flächen), `strich` (Nulllinie bleibt waagerecht), `glas` (blasse Fläche für „war einmal da“, ohne Kanten), `waechst` (wächst weich, federt nicht nach). Keine kippende Waage, keine Trümmer, keine dunklen Seitenflächen. Jeder Balken löst sich aus dem vorigen und gleitet an seinen Platz, die Zahl daran zählt mit. Kamera `NB`/`NC` (1,25 m weg, Maßstab 1), damit kein Balken am Bildrand verblasst.
- **Gold und Messing** spiegeln das Studio (in `buehne()` eingebaut), sonst wirken sie stumpf.
- **Farbwandlung:** `weiss.werte()` (Khronos PBR Neutral), sonst wird das Weiß grau.
- Der Abschnitt darunter gilt weiter für Material, Licht auf den Dingen und Technik, aber nicht mehr für die Orte.

- **Große Welt statt Szenenwechsel (Nutzer, 01.01.2027: „als wäre man in einer großen Welt, wo man hin und her schiebt und mit Zooms arbeitet“):** Ein Film = EINE weiße Welt auf einem Boden (Vorbild `film_tipps.py`, `welt(F, nur=…)`): alle Orte stehen im Abstand von 0,85 m nebeneinander (so dicht, dass beim Fahren nie ein leeres Bild entsteht), alle Stationen bauen dieselbe Welt und teilen sich EINEN Kameraweg `CAM` (`enter=""`, gleiche `mass`). Ablauf: Tisch → Fahrt zu einer **Übersichtstafel mit allen Punkten** (Zeilen klappen nacheinander auf, die Zeile, um die es geht, dreht auf Farbe) → Schwenk in den ersten Punkt → je Thema 0,6 bis 0,9 s seitliche Fahrt. **Keine Nummern an den Orten** („Tipp 5“ sagt der Sprecher, zu sehen ist nur der Inhalt; Nutzer, 01.01.2027). Nichts verschwindet durch Überblenden: Altes sinkt in den Boden oder gleitet aus dem Bild. Der Panda geht bei jeder Fahrt wirklich ein Stück voraus (x 500 → 610 in `FLUSS`), die Kamera holt ihn ein. Marken enden vor der Abfahrt, Zahlen stehen weiß IM Balken statt unter der Linie (dort kleben sie am Untertitel), ein Untertitel endet, bevor der Panda an einer Tafel vorbeigeht (`cap_bis`). Nichts fällt durch den Titel: Blöcke wachsen auseinander, Gegenstände auf dem Tisch klappen auf. Der Tisch am Anfang versinkt vor dem Panda im Boden (nie fährt die Kamera weg, solange er dahinter steht, sonst taucht er unter) und steigt am Ende wieder auf. Vergleiche („teuer gegen günstig“): erst beide Dinge nebeneinander zeigen, dann wächst aus genau diesen beiden das Rechenbeispiel (Nutzer, 01.01.2027).

### Erzählfluss wie „finanzlehre“ (Nutzer, 31.12.2026: „den Flow von ihm … deutlich besser“) – Standard ab jetzt für jeden Film
Gemessen an einem hochgeladenen finanzlehre-Video (85 s). Nur die Machart übernehmen, nie Figur, Logos oder Bilder.
- **Drei feste Zonen, nichts liegt übereinander:** oben Titel (y 346) und Motiv (y 510 bis 945), darunter der Untertitel **immer direkt über dem Kopf** (y ≈ 1000), darunter der Panda **in der Mitte** (x 500, Kopf-Oberkante y 1085, Füße y ≤ 1665). **Untertitel nie auf dem Panda** (ausdrücklicher Wunsch), höchstens zwei Wörter zugleich.
- **Untertitel so groß wie bei finanzlehre (Nutzerwunsch 31.12.2026, am Bildschirmfoto gemessen):** GROSSBUCHSTABEN, Buchstabenhöhe 30 px bei 1080 Breite (Inter 800, 41 px, Kontur 0,18), knapp über dem Kopf. Steht in `filmText.tsx`. Nur Schrift geändert: `tools/film.sh NAME schrift ZIEL.mp4`.
- **Panda immer im Bild und immer vor dem Motiv:** Er bleibt über alle Szenenwechsel stehen, nur die Welt hinter ihm wechselt. Keine Szene ohne Panda (jede Station braucht Schauspiel in `NAMEFilm.tsx`).
- **Groß nach vorn (Größe .70 → .88 in 0,5 s) bei Sätzen an den Zuschauer** („Aber warte“, „Heißt für dich“, „Keine Anlageberatung“), etwa alle 8 bis 10 s; der Kopf bleibt dabei auf derselben Höhe, damit der Untertitel nicht springt.
- **Ruhe zwischen kurzen Wechseln:** ein Motiv je Satz, jedes Teil erscheint einzeln genau auf sein Wort, danach steht das Bild. Pose wechselt mit jeder Aussage (etwa alle 2 s) und wird gehalten.
- **Einstieg und Schluss am Tisch:** Panda hinter dem Tisch mit Kopf, Oberkörper und Händen, Gegenstand klein davor (Kamera etwa 0,34 m weg, Burger rund 480 px breit). **Der Gegenstand darf den Panda im Einstieg nicht verdecken.**
- **Technik:** `fluss=[["wort", x, Kopf-Oberkante, Größe, Dauer], …]` in der Regie-Liste; je Station `bild=[Maßstab, y alt, y neu(, x alt, x neu)]` rückt die fertige 3D-Welt nach oben, ohne neu zu rechnen; Tisch-Szenen `tisch=True` mit `brett`. Außerhalb des gerechneten Bildes füllt `film_komp.py` leere Bühne auf; `rand=SEKUNDE` spiegelt ab dann (Trümmer). Bei Schwenks zeigt `storycam.view` ein verkleinertes Motiv am Szenenwechsel kurz bildfüllend, damit am Rand nichts abgeschnitten wirkt. Bei Tischkanten Maßstab 1 lassen, sonst endet die Kante sichtbar. Schilder unter dem Motiv enden über y 945 oder stehen neben dem Kopf.

### Film auf weißer Bühne: echte 3D-Animation (Nutzer, 30.12.2026: „richtig geile Animationen … geiler und realistischer“) – Standard ab jetzt
- **Ablauf:** `tools/regie_film_NAME.py` (Szenen, Kamera, Panda-Platz, Geräusche `KLANG`, alles an Wörtern festgemacht: `"kracht+0.05"`) → `python3 tools/prep_story.py examples/NAME.json` → `tools/blender/film_NAME.py` (je Szene eine Funktion) mit `film.py NAME alle --skala .667 --proben 4 --faden 2` rechnen (zwei Aufrufe mit je halber Szenenliste gleichzeitig; Abbruch ist egal, fertige Bilder bleiben) → `remotion/src/puppet/NAMEFilm.tsx` (Regiebuch + Schrift) → `tools/film.sh NAME probe 0,.2,…` zum Prüfen → `tools/film.sh NAME video demo/NAME.mp4`. Wortnamen anzeigen: `--zeiten`.
- **Nur Schrift oder Panda geändert:** `tools/film.sh NAME stelle ZIEL.mp4 VON BIS` rechnet nur diese Bilder neu und setzt sie ein. Prüfbilder am Szenenende erst beurteilen, wenn die Szene ganz gerechnet ist. Ton prüfen: `python3 tools/pruef/tonpruef.py NAME ZIEL.mp4`.
- **Rechenzeit:** 62 s Video brauchen etwa 60 bis 90 Minuten; Hintergrundbefehle enden nach zwei Stunden, danach einfach neu starten.
- **Bewegung statt Standbild:** jede Szene hat eine Handlung mit Gewicht: fällt, federt, zerbricht, schießt aus dem Boden, beißt, kippt, blättert. Zerbrechen mit `bruch.zerlege` + `F.physik` (echte Starrkörper, Zeitlupe über `tempo`), Splitter mit `bruch.spritzer`. Vor dem Bruch den heilen Körper zeigen, Bruchstücke erst ab dem Einschlag.
- **Kommt gut:** Hochhäuser (`stadt.py`) schießen um den kleinen blauen Block aus dem Boden; rote Kerze schlägt in grüne Balken ein; Burger beißt sich durch den Hunderter. Die Waage mit zerbrechendem Balken ist abgelöst: Balken laufen jetzt sauber leer.
- **Regeln:** hohe Motive hinter dem Titel → `Titel platte`. Am Übergang alles 0,3 s vorher fertig (letzte 0,3 s schwenkt die Kamera weg). Panda bei Kamerafahrt nach vorn nicht an den Rand treiben lassen (`lage.py`-Prüfung: Füße y ≤ 1850, x ≥ 200 bei Größe .6). Teile, die ihren Platz tauschen, 0,01 s vor dem Bild ausblenden, sonst stehen sie ein Bild lang ineinander.

### Stil „Echt“: fotorealistische Umgebung, Panda unverändert (Nutzer, 28.12.2026: „die ganze Umgebung muss noch realistischer sein … minimalistisch … professioneller“)
Vorlagen waren drei fremde Videos: zehn Blender-Prompts für Realismus sowie News mit gekippten Satellitenkarten. Übernommen ist nur die Machart, keine Bilder daraus. Erstes Video: `demo/kuba_angriff_v2_panda.mp4`.
- **Ablauf:** `tools/blender/real.py` (Baukasten: Material, Modelle, Licht) → `tools/blender/real_kuba.py ZIEL szene entwurf|fertig` (Cycles: je Ort eine Platte mit Überstand 1,5 + Tiefe als `.npy` + Freisteller mit Alpha) →
  `tools/realcomp.py PLATTEN plan.json tools/regie_kuba.py ziel/` (rechnet die Platte über ihre Tiefe auf jede Kamera um = echte Parallaxe; Freisteller, Meer, Rauch, Schnee, Bewegungsunschärfe, Farblook) → wie immer Remotion (`story.sh … video`).
  Cycles für jedes Einzelbild wäre viel zu langsam; Platten kosten etwa 5–10 min je Kern, das Zusammensetzen rund 2 s je Bild.
- **Grenzen:** Kamera nur wenig bewegen (±0,5 m, `"schwung": 0.12`), sonst fehlt Bild am Rand. Weite Rückfahrt = mehrere `blicke`. Bildschirme kommen erst im Zusammenbau scharf dazu (`schirm`), sonst macht der Filmlook sie blass.
- **Die 10 Realismus-Punkte (immer abhaken):** echte Verformung/Relief · gescannte PBR-Oberflächen mit Kratzern und Schmutz · verstreute Kleinteile · weiche Schatten · Spiegelungen · Licht mit Atmosphäre (Dunst, Staub) · Teilchen (Rauch, Schnee, Brösel) ·
  Tiefenunschärfe · Filmlook (AgX Punchy, Korn, leichte Vignette) · Ton genau auf die Handlung.
- **Große Nahobjekte brauchen Details:** Jet mit Blechkarte (`tools/real/blech.py`: Fugen, Nieten, Klappen, Schlieren). Ohne sie wirkt er wie Plastik.
- **Schrift:** Inter ExtraBold weiß mit weichem Schatten, ein Schlüsselwort im roten/blauen Feld; Untertitel weiß, das gesprochene Wort gelb (`Untertitel` in `kubarealGraphics.tsx`); Ortsschilder mit Flagge kleben über `anker` am Ort.
- **Quellen, alle kostenlos, nur Bilddaten:** Oberflächen und Himmel Poly Haven (CC0, `tools/real/texdl.py`, `hdridl.py`, `himmel.py`); Satellitenbild ESA WorldCover 2021 (CC BY 4.0, Zeile „ESA WorldCover / Copernicus 2021, bearbeitet“ muss im Video stehen); Höhen Terrain Tiles (AWS Open Data).
  Netzfreigabe `dl.polyhaven.org` und `ambientcg.com` vom Nutzer erteilt; ambientCG leitet Downloads auf einen gesperrten Server um, also Poly Haven nehmen. Kopfbytes prüfen und Datei vollständig dekodieren, dann erst benutzen.
- Arbeitsordner `/tmp/claude-0/real` (`REAL=`): `tex/`, `sat/`, `bild/`, `puff/`; Skripte dafür in `tools/real/`.
- **Prompt für neue Echt-Videos:** `prompts/echt-look_panda-talks.md` (Tabelle je Satz ausfüllen, Abnahmeliste vor dem Zeigen).
- **Kopfzeile:** `"hinweis": "Nachgestellte Animation"` in der Beispiel-JSON. Nach dem Render an die TikTok-Kennzeichnung für KI-Inhalte erinnern.
- **Storyboard im Echt-Look:** Kulissen in `tools/blender/real_tank.py`, Entwurf `--skala .3 --proben 12`, danach `bash tools/real/tankboard.sh PLATTENORDNER` (Panda, Titel, Untertitel) und `tools/storyboard_pdf.py`.
- **Video zuerst ohne Stimme (Nutzer, 29.12.2026: „mit Soundeffekten, aber ohne Audio, die kommt noch“):** `tools/platzhalter_stimme.py SKRIPT.md examples/NAME_words.json SPUR.wav --sek 25` schätzt die Wortzeiten aus dem Sprechtempo der letzten Aufnahme (21,07 Zeichen je Sekunde), im JSON `"stumm": true` (die Rausch-Spur steuert nur den Mund und kommt nie in den Ton). Kommt die Aufnahme: `words` und `voice` tauschen, `stumm` weg. Alle Zeiten hängen an Wörtern und rutschen mit; Hintergrund und Video neu zusammensetzen, die Platten bleiben.
- **Schnee-Baukasten** (`real_schneefilm.py`, `regie_schnee.py`, `examples/schnee.json`): `weiss()` macht Schnee hell und kühl, `flocken()` ist Schneefall im Raum (nahe Flocken groß und weich), `sturm()` waagerecht. Der Panda steckt im Schnee über `maske` in `StoryShort.tsx`, die Kante kommt aus `schnee_kamm.json` (Anker-Art `linie`). Dinge, an denen die Kamera nah vorbeifährt (Messlatte, Schild, Leitpfosten), immer als Freisteller rendern, sonst entstehen Doppelkanten. Sieht man bei einem schnellen Schwenk vor einer Wand einen Gegenstand doppelt gespiegelt: `tools/real/wand_rand.py`. Zusammensetzen: `NAME=schnee bash tools/real/komp.sh PLATTEN PLAN 4 a:b …`.
- **Tank-Baukasten** (`real_tankfilm.py`, `regie_tank.py`, `examples/tanken.json`): Station `mass` = Maßstab der Kamerawege (0,01 bis 0,1 bei Nahaufnahmen, sonst reißen Kanten auf), `panda_m` = Panda-Größe in Metern, dritte `panda`-Zahl = Höhe des Bodens, `boden` = Kontaktschatten und Spiegelung je Ort, `kopf` = dunkler Verlauf oben. In der Regie: `STREU` (Orte mit langer Kamerafahrt: genaue Tiefen-Umrechnung ohne verformte Säulen), `NAH` (Nahgrenze), `SCHLIEREN` + `"schlieren"` (feinere Bewegungsunschärfe). Zahlen auf Anzeigen kommen als `tafel` (LCD/LED) erst beim Zusammensetzen dazu. Bewegtes, das der Panda anfasst (Kalenderblatt), liegt in einem eigenen Modul ohne bpy (`tank_blatt.py`), aus dem Blender, Regie und Hand dieselbe Bahn lesen.
- **Hand am bewegten Ding:** Modul ohne bpy mit `lauf`/`ort`/`griff(t, E)` (`tank_blatt.py`, `tank_kappe.py`); `prep_story.py` ruft Module ohne `"ab"` mit den Wortzeiten `E` auf. Bild und Hand lesen dieselbe Bahn.
- **Winter-Baukasten** (`tools/blender/real_schnee.py`, Bilder aus `tools/real/bilder_schnee.py`): pegel, zeitung, thermometer, berge, windsack, rakete, strasse, modelle. Glas mit `klarglas` (sonst wird der Inhalt schwarz). Wald kommt aus dem Rundumbild, 3D-Tannen davor versperren nur die Sicht. Neues Storyboard: Motivliste wie `SchneeBoard.tsx` mit `brett(BOARDS, "ordner")`, dann `bash tools/real/schneeboard.sh PLATTENORDNER`.
- **Burger- und Steuer-Baukasten** (`tools/blender/real_burger.py`, `real_steuer.py`, Bilder aus `tools/real/bilder_burger.py` und `bilder_steuer.py`): Burger, `faehnchen` (Preis am Holzspieß), `schein` mit Bissstellen, `regal` mit genauer Stückzahl, `stapel` nach echtem Kursverlauf, `kissen` (Stoffsimulation), `stempel`, `handys`, `konto`, `gesetzbuch`. Alles steht auf der weißen Bühne. `lauf(S)` ist der gemeinsame Startteil.
- **Geld- und Fonds-Baukasten** (`tools/blender/real_wette.py`, Bilder aus `tools/real/bilder_wette.py`): `geldstapel` (Hunderter genau gezählt, Banderole für den Startbetrag), `wirbel` (fliegende Scheine), `block` (500 Würfel = Indexfonds, `weg` bricht Würfel heraus), `kiste` (Hedgefonds, schwarz-gold), `rennen` (Kursbalken gegen Linie), Wettschein.
- **Neues Storyboard (ein Befehl):** Motivliste `NAMEBoard.tsx` in `entry_boards.tsx` eintragen, dann `bash tools/real/board.sh PLATTEN NAME KOMPOSITION ANZAHL`. **Panda hinter Dingen:** in der Szene `vorn=Entfernung` angeben und im Motiv `vorn: true`; alles, was näher ist, liegt vor ihm. Die Tischkante muss näher sein als `vorn`, sonst wird er quer abgeschnitten. Augen und Mund müssen immer über dem Gegenstand liegen. Nebel nach Entfernung: `nebel=(nah, fern, Farbe)`. Erst mit `--skala .3 --proben 12` prüfen, dann `.6` und 20 Strahlen.
- **Zusammensetzen teilen:** Übergänge in Stücke zu 10 Bildern, ruhige Szenen zu 60, vier Stücke zugleich; fertige Bilder nur neu rechnen, wenn sich Plan oder Platte dieser Szene geändert hat.
- **Näher heran nur bis zur Platte:** Kamera nie weiter hinten als die hinterste Platte; mehr Bild außen herum gibt es über `zoom` < 1, das kostet keine Kanten.
- **Platz für den Titel:** Hauptmotive beginnen unterhalb von y = 540, sonst liegt der Titel darauf.
- **Modelle:** nur mit `tools/real/modelldl.py` (Poly Haven, CC0, mit Prüfung), jede Quelle in `SOURCES.md`.

## Börsenbeben (02.01.2027): Regeln für ernste Nachrichten in der großen Welt
- `mouth: "leid"` in `neu/g/roh`: Panda spricht, ohne je zu lächeln. Bei Krieg, Toten und Verlusten immer setzen, die normalen Sprechmünder lächeln.
- **Gleiche Sache, gleiche Form:** Öl ist im ganzen Film dieselbe Säule mit Fass obendrauf, Börse sind Balken an derselben Nulllinie (`gestell`). Verlust hängt nach unten.
- Karte: `karte_()` in `film_boerse.py` (Natural Earth, zugeschnitten); Linien enden schematisch, „Karte schematisch“ dazuschreiben. Bei Toten: Titel ohne Farbe, kein Effekt, keine Zahl, solange sie nicht gesichert ist.
- Prognosen heißen auch im Bild „Prognose“. Das echte Depot des Nutzers nie zeigen.
- `film.sh NAME probe` leert den Bilderordner: fürs Storyboard alle Zeiten in EINEM Aufruf.
- **Einstieg (Wunsch 02.01.2027):** Das Thema passiert dem Panda selbst (er steht auf dem Kurs, der wegbricht), und bei Börsenthemen stehen sofort echte Namen und Werte auf den Balken (`werte()` in `film_boerse.py`), die beim Fallen mitlaufen; darüber klein der Grund. Ein Gegenstand, der nur neben ihm hochgeht, ist zu langweilig.
- Panda fährt auf einem bewegten Gegenstand mit: `traegt=dict(modul, weg)` + gemeinsame Bahn (`tools/blender/beben.py`); Kamera folgt dem Sturz träge, dem Aufstieg sofort. Beim Fallen Mund `oh`, nie `gross` (sieht nach Lachen aus).
- Einstieg vorab als Clip zeigen: `tools/film.sh NAME clip ZIEL.mp4 BILDER`.
- **Plus ist immer grün, Minus immer rot**, auch beim Öl (Wunsch 02.01.2027: „+10 % muss ein grüner Balken sein“). Ein Balken wechselt die Farbe im selben Bild, in dem sein Wert ins Minus springt.
- Stehen Titel und leere Bühne länger als 2 s, gehört ein echter Wert ins Bild (DAX 25.284 bei „Februar 2026“).
- **Mund spricht im Tempo der Aufnahme** (Wunsch 02.01.2027): in der Regie `mund=True` setzen. `tools/mundsync.py` richtet jeden Laut an der echten Stimme aus (m/b/p = Mund zu, o/u = rund), `remotion/src/puppet/Mund.tsx` zeichnet die Originalmünder stufenlos und nie angeschnitten. Prüfen: `python3 tools/mundsync.py STIMME.wav WORTE.json` (Gleichlauf ≥ 0,7 bei 0 bis 17 ms, alle m/b/p geschlossen) und `node remotion/mundtest.cjs ZIEL.png`. Keine feste Mundform über gesprochene Sätze legen, keine Hand vor den Mund (Pose `kinn` meiden).
- **Flüssig statt ruckelig:** immer `fps=60`; Kamerafahrten als `fahrt=[(ab, bis)]` mit 0,7 bis 0,95 s (weich anfahren und auslaufen), Erschütterungen nur schwach (`stoss` ≤ 0,4). Beim Wechsel der Kamera nur die betroffenen Bilder neu rechnen.
