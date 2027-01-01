# Hinweise für Claude

- `src/` ist die „Bitcoin Battlefield“-Live-Visualisierung (siehe README.md).
- `tiktok-clips/` erzeugt Retention-Animationen für TikTok-Videos.
  **Schickt der Nutzer ein Skript, immer den Skill `tiktok-animationen`
  (`.claude/skills/tiktok-animationen/SKILL.md`) befolgen** und die Clips nach
  `tiktok-clips/STYLE.md` bauen.
- Die TikTok-Videos sind **Faceless-Content**: der Nutzer ist nie zu sehen
  (kein Greenscreen, keine Facecam). Jeder Satz bekommt eine vollflächige Animation.
- Aktueller Standard-Stil: **cleanes weißes Design** (lx-Karten in `engine/tr.js`: `lxSpot`, `lxTiles`, `lxChart`, `lxNetwork` – heller Stage `#f5f6f8`, starke Akzentfarben Rot/Grün/Blau/Orange, Spring-Animationen, Count-ups, Bursts). Keine dunklen Stages mehr. Export `--tiktok` + `--alpha`, immer mit „Keine Anlageberatung“.
- **Intro-Pop (Standard):** *Jeder* Clip bekommt automatisch beim Einblenden den lauten Ballon-Pop „POP 7“ (`pop-intro` = `sfx/lib/crafter-elements/pop.mp3`, Gain 10,35 in `render.cjs`). Abschalten per Storyboard `"introPop": false`, nur Clip 01 per `"introPopFirstOnly": true`, Lautstärke per Zahl.
- **Skript-Dramaturgie (Standard):** Immer die *stärkste* Hook zuerst – das spannendste
  Detail (z. B. Manipulation, Insiderkauf, Riesenzahl) sofort zeigen, aber nicht alles
  spoilern. Danach Stück für Stück aufdecken (Wer? Wo? Wie? Folgen?) mit Re-Hooks,
  damit Retention und Watchtime hoch bleiben. Logos/Grafiken/Charts wo möglich.
- **Clips nie generisch und nie abgeschnitten:** Flaggen als echte wehende Flagge am Mast
  (`trFlag`), Animationen (Wellen, Funken, Wackeln) bleiben immer komplett innerhalb der
  Karte – nichts darf über den Rand ragen oder vom Export abgeschnitten werden.
- **Szenen-Standard (cx):** Neue Videos mit den gezeichneten Filmszenen aus `engine/cx.js` bauen
  (`cxDrain`, `cxSwitch`, `cxTimeline`, `cxColumns`, `cxFlow`, `cxDial`, `cxGhost`, `cxCheck`, `cxVote`, `cxScale`,
  `cxOrbit`, `cxGate`, `cxCandles`, `cxBalloon`, `cxPoll`, `cxTA` = Chartanalyse, `cxWhale`, `cxBounce`, `cxLock`, `cxLight`), weiterhin auf hellem Hintergrund. **Keine echten Fotos.**
  Clip 01 braucht immer eine prägnante Aussage und die stärkste, sofort laufende Animation.
- **Fremde Chartanalysen:** Chart mit allen Linien und Zonen nachbauen (`cxTA`), nie als eigene Meinung des Nutzers darstellen. Im Clip und Sprechertext kein Medium nennen, sondern neutral „laut Chartanalyse“ / „Analysten“; die echte Quelle steht im Skript (Faktencheck, Quellen).
- **Bitcoin-Videos:** Nicht mit „Bitcoin ist gefallen“ oder Quanten-Angst einsteigen (zu oft gesehen). Hook = Sneak Peek der Chartanalyse in Clip 01, dazu frische News.
- **Clean-Standard:** Layout ruhig und weiß (keine Strahlen, Partikel, Konfetti), ein großes Hauptobjekt pro Clip, die Animation selbst stark, realistisch und ausgearbeitet (Volumen, Schatten, Gewicht). Börsenvideos zeigen immer die Signalfarben: Grün = Gewinn, Rot = Verlust/Gefahr, Orange = Achtung, Blau = neutral. Nie zwei gleich aussehende Clips hintereinander. Details in `tiktok-clips/STYLE.md`, Prüfung mit `node check.cjs storyboards/<name>.json --boerse`.
- **Serie „Hebelideen im Test“:** Investment- und Hebelideen von Börsenportalen, 65–70 s. Aufbau: Behauptung, Folge X, Aktie, Plan, Hebel, in der Mitte „keine Anlageberatung, nur ein Experiment“ plus Warnhinweis (7 von 10), Check 1 Bewertung, Check 2 Chart (`cxPro` mit echten Tageskursen), Gefahr (Knock-out), Testdepot mit 1.000 € Spielgeld, Zuschauertipp. Startdaten fürs Update-Video stehen im Skript (`skripte/hebelideen-XX-<aktie>.md`). Portal und WKN im Clip nicht nennen.
- **Sprechstil (Standard):** Skripte drastisch und gesprochen formulieren (kurze Sätze, Fragen, Ausrufe) und im Skript zuerst eine „Sprechfassung mit Pausen“ liefern: ⏸️ = ca. 0,7 s stoppen, „·“ = ca. 0,3 s absetzen, **fett** = betonen, dazu Tonfall pro Clip in Klammern. Danach der reine Text ohne Zeichen. Pausen in die Cliplängen einrechnen (ca. 165–185 Wörter für 65–70 s). Vom Nutzer gelieferte Skripte bleiben wortwörtlich.
- **Aktienlastig (Standard):** Aussagen bevorzugt als Chart, Graph, Säulen-, Ring- oder Wasserfalldiagramm zeigen (`cx10`, `cx11`, `cxTA`, `cxPro`) statt als Figuren oder Sinnbilder. Vergleiche von Kursen immer als echter Graph mit echten Kursdaten. Gezeichnete Beispiele im Clip als „Beispiel“ kennzeichnen.
