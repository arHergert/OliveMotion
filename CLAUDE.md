# OliveMotion

Motion-Design als Code: Python und Skia für 2D, Grafikkarte für 3D, synthetischer Ton, ffmpeg für den Film. Der Nutzer beschreibt Szenen, Claude baut sie, der Nutzer prüft Szene für Szene, Claude ändert gezielt. Antworten auf Deutsch.

**Programm und Projekte sind getrennt.** Dieses Repository enthält nur das Programm, den Skill und die Beispiele. Eigene Projekte liegen daneben in `../OliveMotion-Projekte/<name>/` (anderer Ort: Umgebungsvariable `OLIVEMOTION_PROJEKTE`). Kundendaten, Namen und Projektwissen gehören nie ins Repository, auch nicht als Vorbild in den Skill oder in Commit-Texte.

**Für jedes Video zuerst den Skill `motion-video` laden.** Er enthält Ablauf, Bausteine und Gestaltungsregeln.

**Bei einem bestehenden Projekt zuerst `../OliveMotion-Projekte/<name>/STAND.md` lesen**, falls vorhanden: Stand, Vorlieben, technische Hinweise. Nach jeder Abnahme oder wichtigen Entscheidung dort nachtragen, damit die Arbeit auf einem anderen Rechner weitergehen kann.

**Nach jedem fertigen Film (`render` ohne `--draft`) unaufgefordert den Rückblick machen**, Ablauf im Skill `motion-video`. Meldet das Programm `RUECKBLICK OFFEN`, ihn nachholen, bevor am Projekt weitergearbeitet wird. Er verbessert den Skill über `LEHREN.md`.

## Befehle
Windows: in Git Bash `./run.sh`, in PowerShell oder cmd `.\run.bat`, einmalig vorher `setup.bat`. macOS: `bash run.sh`, einmalig vorher `bash setup.sh`, Python liegt dort in `.venv/bin/python` statt `.venv\Scripts\python`. Auf dem Mac gibt es kein OpenGL 4.3: keine Shader-Szenen (`motion.gl`), 3D-Blockfeld nur langsam auf der CPU.

| Befehl | Zweck |
|---|---|
| `new <name>` | Projekt aus `beispiele/_vorlage` in `../OliveMotion-Projekte` anlegen |
| `list <p>` | Szenen, Zeiten, was schon gerechnet ist |
| `sheet <p> [--scene 3] [-n 12]` | Kontaktbogen zum eigenen Prüfen, schnell |
| `still <p> 3@1.5 4.2s` | Einzelbilder in voller Qualität (Szene@Beat, Filmsekunde) |
| `review <p> --draft` | Entwurf und Review-Seite `out/review/index.html` |
| `render <p>` | fertiger Film in `out/<p>.mp4` |
| `render <p> --draft --scene 3` | nur eine Szene |
| `rueckblick <p>` | letzten fertigen Film messen und prüfen |
| `doctor` | Umgebung prüfen |

## Regeln
- Nur geänderte Szenen werden neu gerechnet, der Cache erkennt das selbst. `.cache` nie von Hand löschen, `--scene` beim fertigen Film nicht nötig.
- Änderungen an `common.py` rechnen alle Szenen neu, die es importieren, Änderungen an `motion/core.py`, `ease.py`, `draw.py` alle Szenen aller Projekte. Szeneneigenes gehört in die Szenendatei.
- `motion/` ist die Engine: nur anfassen, wenn ein Baustein in mehreren Projekten gebraucht wird oder einen Fehler hat.
- `beispiele/showreel` ist die Referenz: nicht verändern, sondern daraus abschauen.
- Lange Läufe im Hintergrund starten. Vor dem vollen Rendern immer erst `sheet`.
