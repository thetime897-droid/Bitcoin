# Hinweise für Claude

- `src/` ist die „Bitcoin Battlefield“-Live-Visualisierung (siehe README.md).
- `tiktok-clips/` erzeugt Retention-Animationen für TikTok-Videos.
  **Schickt der Nutzer ein Skript, immer den Skill `tiktok-animationen`
  (`.claude/skills/tiktok-animationen/SKILL.md`) befolgen** und die Clips nach
  `tiktok-clips/STYLE.md` bauen.
- Die TikTok-Videos sind **Faceless-Content**: der Nutzer ist nie zu sehen
  (kein Greenscreen, keine Facecam). Jeder Satz bekommt eine vollflächige Animation.
- Aktueller Standard-Stil: Broker-App-Karten (`theme: tr`), Export `--tiktok` + `--alpha`, immer mit „Keine Anlageberatung“.
- **Intro-Pop (Standard):** *Jeder* Clip bekommt automatisch beim Einblenden den lauten Ballon-Pop „POP 7“ (`pop-intro` = `sfx/lib/crafter-elements/pop.mp3`, Gain 10,35 in `render.cjs`). Abschalten per Storyboard `"introPop": false`, nur Clip 01 per `"introPopFirstOnly": true`, Lautstärke per Zahl.
- **Skript-Dramaturgie (Standard):** Immer die *stärkste* Hook zuerst – das spannendste
  Detail (z. B. Manipulation, Insiderkauf, Riesenzahl) sofort zeigen, aber nicht alles
  spoilern. Danach Stück für Stück aufdecken (Wer? Wo? Wie? Folgen?) mit Re-Hooks,
  damit Retention und Watchtime hoch bleiben. Logos/Grafiken/Charts wo möglich.
- **Clips nie generisch und nie abgeschnitten:** Flaggen als echte wehende Flagge am Mast
  (`trFlag`), Animationen (Wellen, Funken, Wackeln) bleiben immer komplett innerhalb der
  Karte – nichts darf über den Rand ragen oder vom Export abgeschnitten werden.
