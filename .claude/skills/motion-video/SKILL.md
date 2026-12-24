---
name: motion-video
description: Motion-Design-Videos in diesem Projekt planen, bauen, prüfen und nach Feedback ändern. Verwenden, sobald es um ein neues Video, eine Szene, Animation, Assets, Musik, Rendern oder Review-Notizen geht.
---

# Motion-Video

## Ablauf

**Immer zuerst** `LEHREN.md` neben dieser Datei lesen und die offenen Lehren anwenden, die zum Auftrag passen.

**Neues Video**
1. Brief lesen (`BRIEF.md` oder Nachricht). Nur nachfragen, was das Ergebnis stark ändert: Format, Länge, Stil, exakter Text, fehlende Assets. Alles Weitere entscheiden und nennen.
2. `new <name>`, dann `BRIEF.md` füllen: je Szene Bild, Bewegung, Text, Assets, Übergang, Dauer in Beats.
3. Fehlende Assets in `assets/` anlegen. Vektorgrafik als SVG oder direkt in Skia zeichnen, Partikelziele aus Text oder Bild. Fotos und Fotorealistisches kann die Pipeline nicht erzeugen: den Nutzer darum bitten.
4. `project.py` (Zeitleiste), `common.py` (Palette, Schriften), dann eine Datei je Szene.
5. `sheet`, ansehen, Fehler beheben. Bei Übergängen die Bilder direkt vor und nach dem Schnitt mit `still` vergleichen.
6. `audio.py`, dann `review <name> --draft`. Den Pfad zur Review-Seite nennen: Dort entstehen Notizen je Szene, die im Chat eingefügt werden.

**Vorhandenes Video modernisieren**
1. Kontaktbogen und Vollbilder mit ffmpeg ziehen, Texte wörtlich übernehmen. Logos, Porträts und Farben aus Vollbildern gewinnen, aber nach Originaldateien fragen.
2. Musiktempo messen, als `BPM` setzen und Szenen in Vielfachen von 4 Beats planen. Dann lassen sich Szenen später verlängern, ohne den Takt zu verlieren.
3. Wiederkehrende Inhalte (Vorträge, Produkte) als Daten in ein Modul legen, Gestaltung einmal schreiben, Szenendateien nur mit Index aufrufen.

**Änderungsrunde**
1. Notizen einzeln abarbeiten, nur die betroffene Szenendatei öffnen. Zeiten in Notizen zählen ab Szenenbeginn: Beat = Sekunden × BPM / 60.
2. Mit `sheet --scene 3` oder `still` prüfen, nicht mit dem ganzen Film.
3. Wieder `review --draft`. Unter „Änderungen“ in `BRIEF.md` eine Zeile je Szene eintragen.
4. Ist der Entwurf abgenommen: `render <name>` in voller Qualität und Pfad nennen. Vorher nicht: Der volle Lauf dauert Minuten und wird durch jede Notiz hinfällig.
5. Bricht das Schreiben mit `PermissionError` ab, ist die alte Datei in einem Player offen. Nichts schließen, sondern unter neuem Namen (`_v2`, `_v3`) ausgeben.

## Rückblick nach jedem fertigen Film
Pflicht nach jedem `render` ohne `--draft`, ohne dass jemand darum bittet. Das Programm misst jeden Lauf und meldet danach `RUECKBLICK OFFEN: Lauf n`, auch bei `list`. Ein Durchgang je Film, dann ist Schluss: keine Schleife ohne neuen Film, kein erneutes Rendern nur für den Rückblick.

1. **Messen.** `rueckblick <name>` zeigt Tempo je Szene mit Vergleich zum vorigen Lauf, Zahl der Entwürfe, Fehlbilder, leere Flächen, Stillstand und Ton. Auffälliges mit `still` ansehen, Stillstand und leere Flächen können gewollt sein.
2. **Auswerten.** Dazu die Notizen des Nutzers (Chat, „Änderungen“ in `BRIEF.md`) und eigene Fehlversuche nehmen. Drei Fragen: Was lief gut und soll bleiben? Was lief schlecht, und was war die Ursache, nicht nur das Symptom? Welche Notiz wäre vermeidbar gewesen? Rückmeldungen des Nutzers wiegen schwerer als das eigene Urteil. Eine Ursache erst eintragen, wenn eine Gegenprobe sie bestätigt (nur diese eine Sache ändern und neu messen). Vermutungen als solche kennzeichnen.
3. **Frühere Lehren prüfen.** Welche aus `LEHREN.md` wurden angewendet, und haben sie geholfen? Status anpassen, Widerlegtes streichen, zweimal Bestätigtes als Regel in diese Datei übernehmen und dort eine schwächere oder doppelte Regel ersetzen.
4. **Festhalten.** Im Projekt `RUECKBLICK.md` ergänzen, Überschrift genau `## Lauf n`, darunter Gut, Schlecht mit Ursache, Lehren, Vorschläge. Nur damit gilt der Rückblick als erledigt. Vorlieben und Projektwissen zusätzlich in `STAND.md`. Allgemeingültiges ohne Namen und Kundendaten in `LEHREN.md`. Gibt es nichts Neues, genau das hinschreiben, keine Lehre erfinden.
5. **Berichten.** In zwei bis vier Sätzen: was gut lief, was beim nächsten Mal anders wird, welche Vorschläge eine Entscheidung brauchen.

**Selbst ändern** darf der Rückblick nur Texte: `LEHREN.md`, diese Datei, `RUECKBLICK.md`, `STAND.md`. **Nur vorschlagen** und auf ein Ja warten: Änderungen an der Engine `motion/`, am abgenommenen Film und an seinen Szenen sowie Commit und Push. Engine-Änderungen danach mit Zeit vorher und nachher und einem Bildvergleich belegen, sonst zurücknehmen.

## Aufbau
```
../OliveMotion-Projekte/<name>/
  project.py   W, H, FPS, BPM, SCENES = [('s1_name', Beats), ...], OVERLAY, AUDIO
  common.py    palette(...), Schriften, geteilte Maße
  scenes/*.py  je Szene eine Datei
  overlay.py   optional: draw(c, b) über allem, b ab Filmanfang
  audio.py     build(M)
  assets/      Bilder, SVG, Video, Ton, Schriften
  verlauf.jsonl    Messwerte aller Läufe, schreibt das Programm
  RUECKBLICK.md    Auswertung je fertigem Film
```
`BPM = 60` macht 1 Beat = 1 Sekunde, wenn es keine Musik gibt. Wird eine Szene länger, rutschen alle folgenden nach, ohne neu gerechnet zu werden. Ausnahme: Mit Overlay werden verschobene Szenen neu gerechnet.

## Szene schreiben
Entweder 2D, Motion Blur kommt automatisch dazu (16 Zwischenbilder):
```python
from motion import *
from common import *
def draw(c, b, S):          # c Skia-Canvas in logischen Pixeln, b Beat ab Szenenbeginn
    bg(c, 'bg')
    ball(c, 960, 540, 100 * spring((b - 1) * S.spb), paint=P('accent'))
```
oder ein fertiges Bild (3D, Partikel, Shader), Rückgabe float H×W×3, 0..255:
```python
def frame(S): ...           # S.b Beat, S.t Sekunde, S.u 0..1, S.dur, S.w/S.h Ausgabepixel, S.px Maßstab, S.final, S.shutter(0..1)
```
Alles ist eine reine Funktion der Zeit: kein Zustand zwischen Bildern, Zufall nur mit festem Seed. Teures auf Modulebene einmal berechnen.

## Bausteine
| Import | Inhalt |
|---|---|
| `from motion import *` | **Kurven:** `mix cl seg eo eo5 ei eio back spring wob keys`. `spring` und `wob` nehmen Sekunden, also `(b - b0) * S.spb` |
| | **Farbe:** `palette(...) rgb cmix P(farbe, alpha, strich) bg lin srgb` |
| | **Formen:** `at(...)` (Kontext: verschieben, drehen, skalieren), `ball bend ik ticks trim LTRB XYWH Pt` |
| | **Schrift:** `font(name, größe) text(align=0/.5/1) width reveal`, dehnbar: `unit(text, schrift)` → `(Pfad, b/h)` mit `box()`, frei verformbar: `contours()` mit `poly()` |
| | **Assets:** `pic(c, 'logo.png', x, y, w=..)`, `svg(c, 'icon.svg', x, y, w)`, `pic(c, clip('film.mp4', S.t), ...)` |
| `motion.layer` | `over(img, S, fn, alpha)`: 2D über ein `frame()`-Bild legen |
| `motion.pins` | 3D-Blockfeld mit Kugel: `render(S, camera, ball, field)`, `orbit`, `project` |
| `motion.gl` | `Shader(body).render(S, uniform=...)`: freies GLSL. `body` definiert `vec3 image(vec2 p, float b, vec2 seed)`. Dabei: `rot noise fbm sdSphere sdBox sdTorus sdCapsule smin lin srgb`. Damit beliebiges 3D per Raymarching |
| `motion.particles` | `render(S, pos, col)`, Ziele mit `from_text`, `from_image`, Übergang mit `morph` |
| `motion.kernels` | `load_c('datei.c')`: eigene C-Schleifen im Projekt, wird automatisch übersetzt. Exporte mit `API` markieren wie in `beispiele/showreel/burst.c` |
| `motion.synth` | `M.put(bus, beat, klang, gain, pan)`, `M.kick(beat)` für Sidechain, `M.start['szene']`, `load('musik.mp3')`. Klänge: `kick clap hat marimba stab bass pad boom whoosh boing pop`. Sprache auf Bus `voice`, senkt Musik automatisch ab |

Farben und Assets als Text direkt in die Szene schreiben (`'logo.png'`), daran erkennt der Cache, wovon sie abhängt.

## Vorbilder im Showreel
| Effekt | Datei in `beispiele/showreel/scenes` |
|---|---|
| Aufprall, Squash und Stretch, dehnbare Buchstaben, Kamerafahrt | `s1_name.py` |
| Kachelmuster, versetzte Rotation, Farbflutung als Übergang | `s2_pattern.py` |
| Verformte Typo mit gemeinsamer Kante, wegfliegende Buchstaben | `s3_type.py` |
| 3D, Übergang flach zu räumlich, Kamerafahrt | `s4_pins.py` |
| Laufzyklus, Parallaxe, Schal mit Nachlauf, Iris-Blende | `s5_runner.py` |
| Partikel mit eigenem C-Kernel | `s6_particles.py`, `burst.c` |
| Match Cuts um einen festen Punkt | `s7_cuts.py` |
| Endkarte, gestaffelte Zeilen | `s8_card.py` |

## Was gute Ergebnisse ausmacht
- **Eine Idee, die trägt.** Ein Element führt durch den Film und motiviert jeden Übergang. Nicht Effekt an Effekt reihen.
- **Übergänge zuerst planen.** Position und Größe am Ende von Szene A gleich Anfang von Szene B, gemeinsame Werte in `common.py`.
- **Treffer auf Beats**, Bild und Ton aus denselben Zahlen. Schläge mit 1 bis 2 Bildern Squash, danach Nachfedern.
- **Ausholen, Hauptbewegung, Ausschwingen.** Nichts startet oder stoppt linear. Gleiches gestaffelt (0,05 bis 0,15 Beats), nicht gleichzeitig.
- **Lesbarkeit:** Text steht mindestens 1 Sekunde still, kurze Zeilen, mindestens 36 px bei 1080p. Endkarte 1,5 Sekunden oder länger.
- **Palette:** 5 bis 7 satte Farben mit festen Rollen. Hintergrund wechselt mit der Szene, die Hauptfigur behält ihre Farbe.
- **Alles auf ein Raster:** Endkarte und Textblöcke teilen sich linke und rechte Kante.

## Stil für Unternehmen
Das Showreel ist Vorbild für Technik, nicht für den Ton. Für Firmen gilt, wenn der Brief nichts anderes sagt:
- Dynamik über durchgehende, präzise Bewegung (Linie, Bogenkante, Maske). Kein Hüpfen, kein Squash und Stretch, wenig Überschwingen: `eo5` und `eio` statt `spring`.
- Nichts wackelt, blinkt oder pulsiert, während man liest.
- Szenenwechsel über eine Kante in Firmenfarbe. Kein Zoom durch Icons oder Buchstaben.
- Nur Musik. Soundeffekte erst auf Wunsch, Ton kann Claude nicht anhören.
- Personen gleichzeitig und gleich groß zeigen, Fotos ohne dicke Ringe. Hintergrundmuster höchstens 15 % Deckkraft.
- Infoszenen mit Logo, Titel und Person etwa 9 Sekunden.
- Logo-Animation: ein Element führt und deckt den Rest auf.

## CI-Farben exakt treffen
Beim Kodieren verschieben sich Farben um eine Stufe: Aus `F29100` wird im Film `F08F00`. Vor dem ersten vollen Rendern eine Fläche kodieren, Bild zurücklesen, messen und den Palettenwert anpassen. Bekannt: `F29200` ergibt `F29100`, `004D85` ergibt `004D84`. Orange und Blau nicht ineinander überblenden, dazwischen liegt Oliv.

## Typische Fehler, beim Prüfen gezielt suchen
- Text und Punkte am rechten Rand: Breite mit `width()` oder `unit()[1]` ausrechnen, nicht schätzen. Mit dem längsten Text aller Varianten prüfen, auch gegen Porträts daneben.
- Schmale Buchstaben (I, L) nicht auf feste Breite dehnen, sondern `unit(...)[1] * höhe` nehmen.
- Hauptfigur verlässt das Bild oder verschwindet hinter etwas: höchste und tiefste Bewegung als `still` ansehen.
- Effektreste über Schrift: Aufprallstriche vor den Buchstaben zeichnen, damit sie dahinter liegen.
- Hell auf hell bei wechselnden Hintergründen, vor allem beim Overlay.
- Partikel brennen zu Weiß aus: `exposure` senken, Farben je Gruppe statt gemischt.
- Aneinanderstoßende Flächen lassen Haarlinien frei: 0,4 px überlappen.

## Tempo
- Entwurf: halbe Auflösung, 5 Zwischenbilder. Final: volle Auflösung, 16. Mit `BLUR = 24` in der Szenendatei mehr für sehr schnelle Bewegung.
- 2D läuft auf allen Kernen, 3D und Shader auf der Grafikkarte. Stehende Bilder werden erkannt und nur einmal gezeichnet.
- Ist eine 2D-Szene langsamer als etwa 500 ms pro Bild: Pfade und Bilder auf Modulebene vorbereiten, Schleifen über Tausende Elemente in NumPy oder C.
- Fotos und Logos immer mit `pic()` zeichnen. Skia ist auf der CPU nur mit BGRA-Puffer und ohne `MipmapMode.kLinear` schnell, beides regelt `pic()`. Eigene `drawImageRect`-Aufrufe können 40-mal langsamer sein.
- Große halbtransparente Linienmuster auf deckendem Grund mit `paint.setBlendMode(skia.BlendMode.kSrcATop)` zeichnen: gleiches Bild, rund ein Drittel schneller.
- Dauert ein Film auffällig lange, die Angabe ms/Bild je Szene vergleichen und erst messen, dann ändern.
- Zahl der Prozesse begrenzen: Umgebungsvariable `MOTION_WORKERS=4`.
