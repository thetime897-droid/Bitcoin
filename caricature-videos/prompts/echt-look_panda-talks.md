# Prompt: Echt-Look für „Panda investiert Talks“ (verbesserte Fassung, 29.12.2026)

> **Vorrang seit 30.12.2026:** Die Umgebung ist immer die weiße, cleane Bühne (`tools/blender/weiss.py`). Alles, was hier über Orte, Wetter, Straßen oder Zimmer steht, gilt nicht mehr. Material, Licht auf den Gegenständen und Bewegung gelten weiter.

**Ziel:** Ein gezeichneter Panda steht in einer Welt, die wie ein Kinofilm aussieht. Dieser Kontrast ist unser Markenzeichen. Jedes Bild muss auf dem Handy in einer Sekunde verständlich sein, auch ohne Ton.

## 1. Das ändert sich nie
- Panda aus `PandaActor`: Zeichnung, Farben, Anzug, Mimik, Gang. Kein Fell, kein 3D, kein Korn, kein Farbfilter, keine Unschärfe auf ihm.
- Originalstimme ohne Bearbeitung und mit vollständigen Satzenden (keine Schnitte in Wörtern), erster Ton ab Millisekunde 0, Ende genau mit dem letzten Wort.
- Rote Safezone, Untertitel weiß mit gelbem Sprechwort, kleine Kopfzeile oben links.

## 2. Erst die Idee, dann das Bild
Vor dem Bauen je Satz ausfüllen:
| Feld | Frage |
|---|---|
| Aussage | Was soll man nach diesem Satz wissen? Ein Satz. |
| Gegenstand | Welcher **echte** Gegenstand zeigt genau das? (Tankdeckel statt Symbol) |
| Veränderung | Was ist am Ende der Szene anders als am Anfang? |
| Größe | Makro, halbnah oder weit? Nie zweimal dieselbe Größe hintereinander. |
| Licht | Eine Hauptquelle, eine Tageszeit, eine Farbstimmung |
| Panda | Braucht die Szene ihn? Jede dritte Szene ist ein Detailbild ohne ihn. |

Findet sich kein Gegenstand, ist der Satz zu abstrakt: Satz ändern, nicht das Bild vollstopfen.

## 3. Bauplan für Aufmerksamkeit
- **0,0 s:** das **Gesicht des Pandas** füllt das Bild, der wichtigste Gegenstand oder die Schlüsselzahl steht direkt daneben und bewegt sich schon. **0,2 s:** ihm passiert etwas zum Thema (Schneeladung fällt auf den Kopf). **0,5 bis 1,2 s:** er reagiert, weiche Rückfahrt, der Ort ist da. Der Panda ist den ganzen Hook über zu sehen (Pflicht).
- Alle 3 bis 5 s eine neue Bildidee, dazwischen nur kleine Bewegungen.
- **Ein roter Faden:** Gegenstände kommen wieder (Tank offen, später zu). Am Schluss Bezug zum ersten Bild.
- Der wichtigste Nutzen steht in den ersten 15 Sekunden.

## 4. Realismus, der wirklich zählt (nach Wirkung sortiert)
1. **Licht:** echter Himmel (HDRI) plus eine klare Hauptlampe. Echte Schwärzen, nie ein weißer Schleier.
2. **Oberfläche:** jede Fläche mit gescanntem Material, unterschiedlicher Rauheit und Relief. Keine Fläche über 15 % des Bildes ohne Details.
3. **Kontakt:** alles steht auf etwas, wirft Schatten, spiegelt sich im Nassen.
4. **Unschärfe:** 27 bis 35 mm für Orte, Makro mit wenig Schärfentiefe für Details.
5. **Gebrauch:** Tropfen, Kratzer, Rost, Pfützen, Fugen. Abgerundete Kanten.
6. **Maß:** 1 Einheit = 1 Meter, immer etwas Bekanntes zum Vergleich.
7. **Eigenleben:** Regen, Tropfen, flackernde Anzeige, Verkehr, Rauch, Staub im Licht.

## 5. Technik (gemessen, nicht geraten)
- Vier Prozessorkerne, keine Grafikkarte. Cycles für jedes Einzelbild wäre zu langsam.
- **Gewählter Weg:** je Ort eine Cycles-Platte mit Tiefe, bewegte Teile als eigene Freisteller, Kamerafahrt über die Tiefe, dann Wasser, Regen, Rauch, Bewegungsunschärfe und Farblook. Ganzes Video mit elf Orten: gut eine Stunde.
- Reihenfolge: grober Entwurf (unter einer Minute je Bild), ansehen, ausbessern, erst dann fertig rendern.
- Material nur CC0 oder mit erlaubter Nennung, eingetragen in `SOURCES.md`. Dateien vor Nutzung prüfen.

## 6. Ehrlich bleiben
- „Nachgestellte Animation“ in der Kopfzeile. Beispielwerte heißen im Bild „Beispielpreise“, erfundene Belege „kein echter Beleg“.
- Keine echten Personen, keine echten Marken, keine nachgemachten Dokumente. Unbestätigtes mit „laut …“.
- Jede Zahl im Bild hat eine Quelle. Stimmt das Skript nicht genau, vor dem Rendern sagen.
- Beim Hochladen an die TikTok-Kennzeichnung für KI-Inhalte erinnern.

## 7. Abnahme: erst zeigen, wenn alles Ja ist
1. Wirkt das Bild ohne Panda und Schrift wie ein Foto?
2. Versteht man es in einer Sekunde auf Daumennagelgröße?
3. Passen Schatten von Panda und Welt in Richtung und Härte?
4. Ist die Schrift überall lesbar, verdeckt keine Hand eine Beschriftung?
5. Flimmert, springt oder reißt etwas in der Bewegung? (Einstieg Bild für Bild prüfen)
6. Hat jede Szene eine andere Größe oder Stimmung als die davor?
7. Was sieht noch künstlich aus? Ehrlich dazuschreiben.

## 8. Ablauf
Skript und Faktencheck → Storyboard mit echten Bildern → **Okay abwarten** → Aufnahme → Video → Selbstprüfung → Zahlen aus TikTok ins `LERNTAGEBUCH.md`, daraus eine Verbesserung für das nächste Video.
