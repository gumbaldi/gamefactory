# Vom Entwurf zum Spielobjekt

[Übersicht](README.md) · [Werkzeugkatalog](WERKZEUGE.md)

## Empfohlener erster Versuch

1. **Spielansicht festlegen.** Ein häufig sichtbares Objekt wählen. Größe,
   Kameradistanz, Hintergrund und wichtigste Erkennungsmerkmale festhalten.
2. **Form testen.** Mit einfachen Körpern beginnen. Bleibt die Silhouette im
   kleinen Bild verständlich? Erst danach Details ausarbeiten.
3. **Entwürfe vergleichen.** Bei gleicher Perspektive jeweils nur Form, Farbe
   oder Material ändern. Für Modellvorlagen neutrale Beleuchtung und gleich
   große Ansichten von vorn, hinten und der Seite anfordern.
4. **Quelle und Export trennen.** Bearbeitbare Dateien erhalten. Bei 3D zunächst
   GLB erproben. Maßstab, Ausrichtung, Ursprung, UVs und Flächennormalen prüfen.
   Eine markante Kante und ein asymmetrisches Detail machen Importfehler sichtbar.
5. **Material prüfen.** Grundfarbe ohne eingebrannte Schatten anlegen.
   Rauheit steuert die Breite der Glanzlichter, Metallanteil das Materialverhalten.
   Normalenkarten liefern kleine Oberflächendetails. Die Außenkontur braucht Geometrie.
   Kachelbare Texturen mindestens als 3 × 3 Wiederholung ansehen.
6. **Im Spiel abnehmen.** Aus der üblichen Entfernung und in Bewegung prüfen.
   Quellen und Nutzungsrechte im Spielrepo festhalten. Den Export aus der Quelle
   wiederholen, damit spätere Änderungen keine Handarbeit am Export erfordern.

## Erprobt – Grafikänderungen vergleichen

Mit Godot 4.7.2 unter Linux und im Chromium-Webexport ließ sich eine identische
Eingabefolge bis zum gleichen Simulationszustand wiederholen. Feste Kamerapunkte
lieferten vergleichbare Bilder. Der Ablauf eignet sich für Vorher-Nachher-Vergleiche.

- Pro Plattform Auflösung, Renderer, Szene und Eingabefolge konstant halten.
- Je Durchlauf eine Änderung aktivieren. Bilder am gleichen Simulationstakt sichern.
- Bildzeiten ohne Aufnahmepausen messen. Stichprobengröße, Mittelwert und
  95. Perzentil protokollieren. Bei knappen Unterschieden Läufe wiederholen.
- Spielzustand getrennt vergleichen. Gleiche Endpositionen belegen keine Bildqualität.
- Software-Rendering kennzeichnen. Daraus lässt sich keine GPU-Leistung ableiten.

## Erfahrungen festhalten

- **Aufgabe und Vergleich** – Was sollte besser werden, welche Alternative gab es?
- **Umgebung** – Datum, Versionen, Plattform, Renderer und relevante Hardware.
- **Wiederholung** – Eingabe, Schritte, Einstellungen und erwartetes Ergebnis.
- **Befund** – Was funktionierte, was scheiterte, wie viel Nacharbeit blieb?
- **Empfehlung** – Für welchen Einsatz lohnt sich das Verfahren und wo endet die Aussage?

## Grafikwerkzeuge unter WSL2 am 20.12.2026

AlmaLinux 9, x86_64, WSLg und Godot 4.7.2. Für grafische Befehle bei fehlender
Anzeigevariable `export DISPLAY=:0` verwenden. Die Tests liefen außerhalb des Spiels.

- **Blender 4.5.18 LTS** aus dem Linux-Archiv. Mit
  `blender -b --factory-startup --python-exit-code 1 -P test.py` zwei verschieden
  hohe Zylinder per Python erzeugt und mit `bpy.ops.export_scene.gltf(filepath='probe.glb')`
  ausgegeben. Godots GLTFDocument lud beide Objekte. Animationen sind offen.
- **Material Maker 1.8** aus dem Linux-Archiv. Mit
  `material-maker --export-material --target Godot -o "$PWD/out/" "$PWD/examples/improved_brick.ptex"`
  das mitgelieferte Beispiel in einen vorhandenen Ordner exportiert. In einem
  separaten Godot-Projekt nach `godot --headless --editor --import` die TRES-Datei
  geladen und Albedo, Normalen, Höhe und ORM als Texturen geprüft. Das Beispiel
  dient nur zum Werkzeugtest.
- **ImageMagick 7.1.2-31** aus einer eigenen Micromamba-Umgebung mit conda-forge.
  `magick montage *.png -tile 2x2 -geometry 200x200+2+2 preview.png` erzeugte aus
  vier Karten eine Übersicht mit 408 × 408 Pixeln.
- **Krita 5.3.5** als Benutzer-Flatpak von Flathub.
  `krita --export --export-filename="$PWD/out.png" "$PWD/preview.png"` und
  `magick compare -metric RMSE preview.png out.png null:` ergaben einen Pixelfehler
  von null. Krita warnte beim Beenden vor verbliebenen Bildkacheln im Speicher.
  Ebenenbearbeitung und interaktives Malen bleiben offen.

Die AppImages von Krita 5.3.5 und 5.2.11 sowie ImageMagick 7.1.2-38 verlangten
GLIBC_2.35. Die isolierten Alternativen funktionierten ohne Austausch der Systembibliotheken.

**Grenze bei Material Maker 1.8** – Zwei Exporte lieferten pixelgleiche Karten.
Bei einem davon endete der Prozess erst durch das Zeitlimit nach 35 Sekunden.
Ein weiterer Versuch brach mit Exit-Code 139 ohne Ausgabe ab. Für unbeaufsichtigte
Stapelverarbeitung vorerst ungeeignet. Immer in einen leeren Ordner exportieren,
Prozessstatus prüfen und Dateien separat in Godot laden.

## Deutsche Sprachproben

- **Aufgabe und Vergleich** – Eine eigene Figur zuerst frei beschreiben, anschließend
  mehrere Sätze mit derselben synthetischen Aufnahme als Referenz erzeugen.
- **Umgebung** – 20.12.2026, Linux unter WSL, Ryzen 7 9700X, Python 3.11,
  qwen-tts 0.1.1, PyTorch 2.16.0 CPU, Godot 4.7.2.
- **Wiederholung** – Mit Qwen3-TTS 12Hz 1.7B VoiceDesign eine kurze deutsche Zeile
  mit Pointe erzeugen. Zwei Kandidaten auf einer lokalen Seite direkt vergleichen.
  Favoriten als WAV mit passendem Transkript an das Base-Modell derselben Reihe
  übergeben. Für Rufe eine eigene expressive Referenz testen. In Godot das Laden
  und einmalige Abspielen der Clips prüfen.
- **Befund** – Lokale Erzeugung und Wiedergabe funktionierten. Kürzere Sprechpausen
  und abschnittsweise Tempoänderungen mit FFmpeg atempo erlaubten direkte Vergleiche
  bei gleicher Tonhöhe. Ausgeschriebenes Lachen klang teils künstlich. Whisper Base
  verwechselte Wörter, die Whisper Medium korrekt erkannte.
- **Empfehlung** – Für vorproduzierte kurze Reaktionen geeignet. Transkription prüft
  nur die Wortfolge. Ausdruck, Rollenklang und Verständlichkeit im Spiel getrennt
  beurteilen. Echtzeitfähigkeit wurde nicht geprüft.

## WebGL-Ladepausen von der Spielgeschwindigkeit unterscheiden

- **Prüfstand** – Godot 4.7.2, Chrome mit SwiftShader und Windows-Chrome mit ANGLE/D3D11 auf einer RX 580. Den aktiven WebGL-Renderer und die tatsächliche Canvasgröße im laufenden Spiel auslesen.
- **Wiederholung** – Dieselbe Szene im frischen Browserprofil und nach erneutem Laden messen. Beim Levelwechsel den Auslöser, den größten Abstand zwischen zwei Browserbildern und das erste Simulationsbild getrennt erfassen. Beim ersten Schuss den Munitionsverbrauch mitprotokollieren.
- **Befund** – Mehrere Materialkanäle eines GLB können auf dasselbe Bild zeigen. Bei einer nachträglichen Mipmap-Erzeugung löste jedes unbedachte `get_image()` eine synchrone GPU-Rücklese aus. Wiederverwendung je Textur senkte die Zahl der Zugriffe. Ein verbleibender Stillstand beim ersten Zeichnen hatte eine andere Ursache. Gestaffelte Zeichenbilder hinter der Ladefläche verkürzten die größte Pause, konnten aber die Zeit bis zur Spielbereitschaft verlängern.
