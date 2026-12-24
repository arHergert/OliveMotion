<p align="center"><img src="marke/olive.svg" width="112" alt="OliveMotion Logo"></p>
<h1 align="center">OliveMotion</h1>
<p align="center">Motion-Design-Pipeline für Claude Code. Du beschreibst Szenen, Claude schreibt sie als Code und rendert den Film.</p>

![Zwölf Bilder aus dem Showreel](marke/showreel.jpg)

2D mit Python und Skia, 3D auf der Grafikkarte, synthetischer Ton, ffmpeg für den fertigen Film. Nur geänderte Szenen werden neu gerechnet.

## Einmal einrichten
Nötig ist Python 3.10 bis 3.13, alles andere kommt automatisch.

| | Python installieren | Einrichten |
|---|---|---|
| **Windows** | `winget install Python.Python.3.12` | `setup.bat` doppelklicken |
| **macOS** | `brew install python@3.12` | `bash setup.sh` |

Danach den Ordner in Claude Code öffnen. Auf dem Mac gibt es kein OpenGL 4.3: 2D läuft normal, 3D-Blöcke rechnen langsamer auf der CPU, Shader-Szenen gehen nicht. Entwickelt und getestet ist OliveMotion unter Windows, macOS ist vorbereitet, aber noch nicht erprobt.

## Programm und Projekte
Deine Videos liegen getrennt vom Programm in einem Ordner daneben. So landen Kundendaten nie im Repository.
```
OliveMotion/             dieses Repository: Programm, Skill, Beispiele
OliveMotion-Projekte/    deine Videos, entsteht beim ersten eigenen Projekt
  <name>/
```
Einen anderen Ort legst du mit der Umgebungsvariable `OLIVEMOTION_PROJEKTE` fest.

## So arbeitest du
1. **Idee beschreiben.** Im Chat, oder `beispiele/_vorlage/BRIEF.md` als Muster ausfüllen. Assets nennst du oder legst sie in den Projektordner unter `assets/`.
2. **Entwurf ansehen.** Claude baut die Review-Seite `out/review/index.html` im Projektordner. Jede Szene läuft dort als Schleife, daneben schreibst du Notizen. „Zeitpunkt einfügen“ übernimmt die aktuelle Sekunde.
3. **„Notizen kopieren“** und im Chat einfügen. Claude ändert die betroffenen Szenen, nur diese werden neu gerechnet.
4. **Passt alles?** Dann rendert Claude in voller Qualität nach `out/<name>.mp4`.
5. **Rückblick.** Nach jedem fertigen Film misst OliveMotion Tempo, Bild und Ton. Claude wertet das zusammen mit deinen Notizen aus und hält Lehren fest, die beim nächsten Video gelten. Am Programm selbst ändert Claude dabei nichts ohne dein Ja.

Beispiel für den Start: *„Neues Video ‚launch‘, 10 Sekunden, 1080×1920 für Instagram. Szene 1: Das Logo fällt von oben, prallt auf und …“*

## Selbst starten
Unter Windows `run.bat`, auf dem Mac `bash run.sh`:

| Befehl | Zweck |
|---|---|
| `run.bat render showreel` | das mitgelieferte Showreel rechnen |
| `run.bat new launch` | neues Projekt anlegen |
| `run.bat --help` | alle Befehle |

## Auf einen anderen Rechner umziehen
1. Dieses Repository klonen und den Ordner `OliveMotion-Projekte` daneben kopieren. Die `.cache`-Ordner darin kannst du weglassen.
2. Auf dem neuen Rechner einrichten wie oben.
3. Den Ordner `OliveMotion` in Claude Code öffnen und sagen, an welchem Projekt es weitergeht. Der Stand steht in `STAND.md` im Projektordner.

## Schriften
Anton und Inter, beide SIL Open Font License (Texte in `fonts/`). Die C-Rechenkerne werden beim ersten Start automatisch übersetzt.
