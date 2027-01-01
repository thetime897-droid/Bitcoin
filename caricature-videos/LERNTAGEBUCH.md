# Lerntagebuch der Videos

Vor jedem neuen Video lesen, nach jeder Rückmeldung ergänzen. Zahlen und Zuschauerreaktionen kommen vom Nutzer; nichts schätzen oder erfinden.

## So arbeiten wir
1. Der Nutzer schickt seine Sprachaufnahme (oder Notizen).
2. Vor dem Bauen: die offenen Punkte unten lesen und **1–2 davon** gezielt verbessern. Der Grundstil bleibt gleich.
3. Nach dem Video: hier eintragen, was neu probiert wurde.
4. Nach dem Posten: Rückmeldung eintragen (Aufrufe, durchschnittliche Wiedergabedauer, bis zum Ende gesehen, Kommentare, eigener Eindruck).
5. Was gut ankam, wird feste Regel in `CLAUDE.md`. Was schlecht ankam, fliegt raus.

## Videos
| Video | Datei | Neu probiert | Rückmeldung Nutzer | Zahlen von TikTok |
|---|---|---|---|---|
| Kipp-Turm | `demo/kipp_turm_panda.mp4` | Kamera zuerst, dann Panda; echter Gang | Stil fortgesetzt | – |
| Türkei-Skandal | `demo/tuerkei_skandal_panda.mp4` | Einstieg mit Parlament und Überflug | Style und Kamerafahrten gut, Zooms „super“; dumpfe Geräusche und zu viele Whooshs entfernt | – |
| KI-Geldkreislauf | `demo/ki_geldkreislauf_panda.mp4` | eigenes Skript, Alltagsvergleich, zählbare Zahlen, Klonstimme | Aufmachung und Schnitt behalten | – |
| Tagesnews 23.12. | `demo/tagesnews_2312_panda.mp4` | Themenzähler, 5 Themen in 47 s, Boten über den Schnitt, kurze Schwenks, Blick vor der Geste, Häuser mit Rahmen und Spiegelung | Stimmbearbeitung „extrem schlimm“ → Originalklang; Ton muss in der ersten Millisekunde beginnen (vorher 0,24 s Stille) | – |
| Talks 1: Bargeld | `demo/bargeld_panda.mp4` | Erstes Video für „Panda investiert Talks“: ein Thema, 9 Orte, weiche Schatten, echte Europakarte, Requisiten wechseln in der Hand (Scheinfächer, Karte), Schlussfrage im Bild; Fassung 2: ruhigere Kamera, Menschen, iPhone mit gesperrtem Konto, natürliches Licht | Fassung 1: Schnitt etwas zu schnell, zu viele Effekte, Figuren und Handy zu künstlich; Whooshs behalten. Fassung 2 „schon sehr gut“, nur die Käfer als Cyberangriff unklar → Hacker, Datenströme, brechender Schild | – |
| Talks 2: Mehrwertsteuer | `demo/mehrwertsteuer_panda.mp4` | Erstes Video ganz in der TikTok-Safezone (roter Rahmen des Nutzers, siehe CLAUDE.md), Kopfzeile nur noch winzig; Weniger Orte (6), dafür je zwei Bildideen und eine längere Kamerafahrt innerhalb eines Ortes (Haushalt → Steuerschraube); Zahlen in Bild und Grafik gekoppelt (12 × 30 €); Requisiten Kassenbon und Einkaufstüte; Einstieg v3: kleine Zooms auf „Merz“/„Versprechen“, Titel „WORTBRUCH?“ zerreißt; Ende ohne Auslauf | Erster Einstieg war „zu langweilig“ (1,5 s fast Stillstand) → Abrissbirne gebaut, war zu viel → kleine Zooms; strenge Werbe-Safezone verworfen, roter Rahmen bleibt | – |
| Talks 3: Super-KI | `demo/super_ki_panda.mp4` (Storyboard `storyboards/2026-12-24_super-ki.pdf`) | Storyboard mit echten Bildern vor dem Endvideo; ein Roboter als roter Faden durch alle 7 Orte; Licht „glanz“ (glatte Flächen spiegeln Himmel und Boden); Panda: Blick und Gewicht 0,16 s vor der Geste (`g()` in `superActs.tsx`), greift den Bremshebel; je Szene ein Ereignis genau auf dem Schlüsselwort; Gegenstände fliegen mit in die nächste Szene (König, Gesetz, KI-Chip) | Storyboard ohne Änderung angenommen | – |
| Talks 4: Tauben-Drohne | `demo/tauben_drohne_panda.mp4` (Storyboard `storyboards/2026-12-25_tauben-drohne.pdf`) | Kino-Licht (`tools/kino.py`: Sonne, lange Schatten, Tiefenschärfe, Schärfe wandert zum Panda), realistische Taube (`tools/blender/vogel.py`: Federn, Lider, Kopfrucken, Schwingen), weniger und längere Kamerafahrten; Firmenangaben im Bild als solche beschriftet | Storyboard freigegeben, Wunsch: Taube realistischer, Video cinematischer | – |
| Talks: 5 Geldtipps 2027 | `demo/5_geldtipps_panda.mp4` | eine große Welt mit einem Kameraweg statt Szenenwechseln, v2: Übersichtstafel mit allen 5 Tipps, Schwenk in Tipp 5, keine Nummern an den Orten, Panda geht voraus, nie ein leeres Bild; Kosten als teurer und günstiger ETF nebeneinander, daraus wächst das Beispiel | Wunsch: erst zwei ETFs zeigen, dann rechnen; dann: Kamerafahrt zur Liste statt Nummern | – |

**Motto (Nutzer, 24.12.2026): „immer weiter improven“** – jedes Video ein Stück besser als das davor: Animation, Weichheit, Panda.

## Was besser werden soll (Nutzerwunsch, 23.12.2026)
- **Super-KI v2 (25.12.2026, `demo/super_ki_v2_panda.mp4`):** neuer Einstieg (Roboterauge direkt vor der Linse → Rückfahrt), Panda kommt viermal nach vorn, Blickkontakt, Zwinkern,
  Klopfen an die Scheibe, blasserer Hintergrund. Beide Fassungen vergleichen: Welche hält die Zuschauer in den ersten 3 Sekunden besser?
- **Super-KI v3 (25.12.2026, `demo/super_ki_v3_panda.mp4`):** Hand fest am Bremshebel, langer Gang auf den Zuschauer beim Zitat, danach wechselt die Welt hinter dem stehenden Panda zu „2027“.
- **Kuba-Angriff, reine News (28.12.2026, `demo/kuba_angriff_panda.mp4`):** Einstieg mit Jet direkt vor der Linse, dann Rückfahrt auf die Karte; 11 Orte in 46,8 s. Gelernt: Dinge, die von unten ins Bild kommen, liegen sofort über Panda und Untertitel, also immer von der Seite einfliegen lassen; Sprechblasen erst zeigen, wenn ihr erstes Wort fällt (sonst leer); Schilder am Ufer verdeckt der Panda, über den Flaggen sind sie frei.
- **Kuba-Angriff v2, Echt-Look (29.12.2026, `demo/kuba_angriff_v2_panda.mp4`):** gleiche Stimme, ganze Umgebung fotorealistisch, Panda unverändert. Gelernt: durchsichtige Dunstflächen aus der Tiefe nehmen (sonst werden Wolken abgeschnitten); bei Rückfahrten früh auf die hintere Platte wechseln; Meer ohne grobe Spiegelflecken braucht mehr Rauheit; Hände nie vor Beschriftungen. Noch offen: Wolken und Laub bewegen sich nicht, Bäume am Flugplatz und Tannen am Kreml sind vereinfacht, fast alle Außenorte haben dieselbe Tageszeit.
- **Tanken, 3 Dinge (29.12.2026, `demo/tanken_panda.mp4`):** eigene Stimme, 45 s, 9 Orte. Zapfpistole direkt vor der Linse, Tropfen fällt, Rückfahrt in den Regen; Panda reißt das Kalenderblatt wirklich ab; Tankuhr und Blick durch die Scheibe; Preismast springt immer schneller; seine Hand schraubt den Tankdeckel auf und zu (roter Faden zum „Deckel“). Gelernt: Kameraweg quer zur Platte reißt nahe Kästen auf (Bon-Drucker, deshalb nur gerade zurück und drehen); fertige Autobahn-Lampen spiegeln sich in den Zahlen, also das Glas vorher abdunkeln; Versprecher in der Aufnahme mit dem Skript vergleichen („17 Prozent“ statt „17 Cent“); weiche Übergänge brauchen nur so viele Zwischenbilder, wie die Kamera schnell ist.
- **Schnee in NRW, 3 Dinge (29.12.2026, `demo/schnee_panda.mp4`):** Einstieg mit dem Pandagesicht groß im Bild, Schneeladung fällt auf den Kopf, er schüttelt sich, zeigt drei Finger, springt aus der Wehe. **Rückmeldung Nutzer: „Einstieg ist super“** → Muster behalten: Panda selbst ist das große Motiv, ihm passiert in den ersten 0,2 s etwas, dann Rückfahrt in zwei Stufen (erst halbnah, beim Sprung ganz). Stimme steht im Vordergrund: Effekte liegen rund 28 dB darunter. Gelernt: lange Schlusssätze brauchen ein zweites Ereignis (Vergleichslinie „doppelt so viel“ zwischen den Gläsern); die Kamera nie seitlich von der Platte wegrücken, lieber neu aus der richtigen Position rendern; Schneefall in Innenräumen nur hinter der Scheibe (Tiefe). **Rückmeldung Nutzer zur ersten Fassung:** Satzenden abgeschnitten, Ton stellenweise unsauber → Ursache war `pausen.py`, Fassung 2 nutzt die Aufnahme ungeschnitten. Einstieg mit Panda wird Pflicht für alle Videos. **Zweite Rückmeldung:** Wörter ganz, aber ohne Stille zwischen den Sätzen → `naht.py` überlagert statt zu schneiden (Fassung 3). Noch offen: Panda steht am Berghang wie ein Riese vor den Tannen, Dorfhäuser sind schlicht.
- **Storyboards Cheeseburger und Aktienverluste (30.12.2026):** ein roter Faden je Video (Preisfähnchen und Schein; Schranken, die dreimal wiederkommen). Panda steht jetzt auch hinter Tisch und Gegenständen. Gelernt: Gesicht immer über den Gegenstand setzen; im Storyboard drei Bilder für die erste Sekunde zeigen. **Rückmeldung Nutzer: realistische Dinge ja, aber die Hintergründe (Straße, Zimmer) passten nicht; zurück zur weißen, cleanen Umgebung, in jedem Video gleich.** Umgesetzt mit `weiss.py`; ein Motiv vor Weiß wirkt sofort hochwertiger. **Rückmeldung zur weißen Fassung: „eigentlich schon recht gut“; bei Geld, Aktien und Steuern zusätzlich Börsencharts mit grünen und roten Balken, professioneller.** Umgesetzt mit `chart.py`. **Danach: Schranke, Gitter und Jahresregal waren zu wortwörtlich; Bilder sollen zum Gesamtzusammenhang des Videos passen.** Ersetzt durch Bescheid, Depot auf dem Handy und Balken an der Nulllinie, die durch das ganze Video laufen. Regel steht in CLAUDE.md.
- **Aus der Selbstprüfung Talks 3:** alte Überschrift 0,26 s vor der neuen ausblenden (sonst liegen beide übereinander); ruhige Stellen bei 9–10,5 s und 19,5 s noch mehr beleben; Boten nie über den Titel fliegen lassen.
- **Panda echter bewegen** (erster Schritt 23.12.: Blick und Kopf vor der Geste, Standbein vor dem Gehen, weiches Auslaufen): Gewicht verlagern vor dem Schritt, Blick geht vor der Geste zum Ziel, Hände greifen Dinge genau (Automat: Hand liegt noch
  unter dem Münzschlitz), Nachschwingen von Ohren und Sakko, weicheres Abbremsen.
- **Übergänge noch flüssiger** (erster Schritt 23.12.: Boten, kurze Schwenks, längere Mischung; als Nächstes Boten auch in 3D statt gezeichnet): ein Gegenstand führt in die nächste Szene (z. B. Geldschein fliegt mit), Kamera ohne leere Zwischenbilder
  (bei „hoch“ und „schwenk“ ist kurz nur Himmel zu sehen).
- **Gebäude realistischer, aber hell und clean** (erster Schritt 23.12.: `fassade`, `kapitol`; offen sind weichere Schatten): Fassadentiefe, Fensterrahmen, Türen, Dachkanten, Spiegelung im Glas, weichere Schatten.
- **Sound:** feinere, räumliche Geräusche passend zur Handlung, mehr Abwechslung bei Pops; Sound-Regel in `CLAUDE.md` gilt weiter.
- **Aufnahme:** Die Datei vom 23.12. hatte oberhalb von etwa 4,5 kHz fast keine Höhen mehr (vermutlich App-Rauschunterdrückung oder starker Export). Nicht künstlich
  ergänzen (abgelehnt); bessere Qualität nur über die Aufnahme selbst.

## 30.12.2026: Storyboard „Die Millionen-Wette“ (Buffett, Indexfonds gegen Hedgefonds)
- Erstes Storyboard, das von Anfang an nach der Regel „Gesamtzusammenhang“ gebaut ist: Wettschein, blauer Block aus 500 Würfeln, schwarz-goldene Kiste und Geldstapel tragen alle 14 Szenen. Zahlen stecken in der Menge (185 von 500 Würfeln fallen = −37 %, 136 und 226 Hunderter).
- Feste Farben je Seite (Blau = Indexfonds, Schwarz-Gold = Profis) machen jede Szene ohne Ton verständlich.
- Jahreswerte gegen veröffentlichte Zwischenstände nachrechnen; was nur als Schnitt belegt ist, auch nur als Schnitt zeigen.
- Rückmeldung steht noch aus.

## 30.12.2026: Drei Filme auf der weißen Bühne (Wette, Burger, Steuer)
- Nutzer: „richtig geile Animationen für einer gegen die gesamte Wall Street und als die Börse zusammenbricht … geiler und realistischer“. Lösung: keine bewegten Standbilder mehr, sondern jede Szene als echte 3D-Animation mit Physik und Bewegungsunschärfe.
- „Über 200 Hedgefonds“ ist belegt (Buffetts Brief, u. a. Fortune 25.02.2017), 2008 lagen alle fünf Profi-Fonds vor dem Indexfonds.
- Gelernt: vier Lichtproben reichen mit Entrauschen; langsame Bewegungen nur jedes zweite bis achte Bild rechnen, den Rest liefert der Bildfluss (`film_komp.py`).

## 31.12.2026: Burger und Wette neu im Fluss von „finanzlehre“
- Nutzer: Burger verdeckte den Panda im Einstieg; Untertitel lagen auf dem Panda; er stand zu tief und am Rand; „den Flow von ihm“.
- Messung am Referenzvideo: Figur immer genau in der Mitte und nie weg, Kopf immer auf gleicher Höhe, Untertitel ein Wort über dem Kopf, Info nur in der oberen Hälfte. Wechsel dauern 0,5 bis 1,2 s, dazwischen steht das Bild (mittlere Bildänderung 1,3 gegen 3,6 im alten Burger-Video).
- Gelernt: Motive waren nicht zu groß, sie standen nur zu tief. Die weiße Bühne lässt sich nachträglich verschieben und auffüllen, deshalb mussten nur wenige Szenen neu gerechnet werden.
- Gelernt: verkleinerte Motive wirkten beim Hereinschwenken mitten im Bild abgeschnitten. Jetzt sind sie am Schnitt kurz bildfüllend und ziehen sich dann an ihren Platz zurück.
- Nutzer: Untertitel so groß wie bei finanzlehre. Gemessen: 30 px Buchstabenhöhe in Großbuchstaben, unsere waren rund 50 px. Kleinere Untertitel lassen auch die Diagramme frei.
