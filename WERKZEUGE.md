# Werkzeugkatalog

[Übersicht](README.md) · [Praxisleitfaden](PRAXIS.md)

Die erste Wahl richtet sich nach dem Ergebnis, das im Spiel gebraucht wird.
Die Tabellen sind keine gemeinsame Installationsliste.

## 3D und Darstellung

| Aufgabe | Erste Wahl | Stand und Prüfung |
|---|---|---|
| Spielbare Szene, Beleuchtung, Shader und Import | Godot 4 | Erprobt für 3D-Szenen unter Linux und im Browser. Den konkreten Import separat testen. |
| Einfache geometrische Platzhalter oder viele Varianten | GDScript mit Godot-Primitiven oder SurfaceTool | Erprobt. Maße und Silhouette aus Spielentfernung prüfen. Bei aufwendigen Formen zu Blender wechseln. |
| Ausgearbeitete Modelle, UVs, Skelett und Animation | Blender | Vorschlag. Ein Modell als GLB exportieren und Größe, Drehpunkt, Materialien und gegebenenfalls Animation in der Engine prüfen. |
| Wiederkehrende Bauteile, Varianten und Vorschauen | Blender mit Python (bpy) | GLB-Export erprobt. Zwei Varianten ohne Bedienung der Oberfläche erzeugen, erneut exportieren und die Ergebnisse vergleichen. |

## Bilder und Oberflächen

| Aufgabe | Erste Wahl | Stand und Prüfung |
|---|---|---|
| Malerei, Konzeptbilder überarbeiten, Texturdetails | Krita | PNG-Export erprobt. Ebenen erhalten und den PNG-Export in Spielgröße beurteilen. |
| Logos, Symbole, Schilder und HUD | Inkscape | Vorschlag. SVG als Quelle behalten und Lesbarkeit bei kleinster Anzeigegröße prüfen. |
| Masken, Freistellen und Korrekturen an Rasterbildern | GIMP | Vorschlag. Transparente Kanten vor hellem und dunklem Grund prüfen. Nur ergänzen, wenn der vorhandene Editor nicht ausreicht. |
| Wiederholbare, kachelbare PBR-Materialien | Material Maker | Godot-Export instabil. Farb-, Normalen- und Rauheitskarten auf einer großen Fläche unter bewegtem Licht prüfen. |
| Viele Bilder skalieren, konvertieren und zu Vergleichstafeln zusammenstellen | ImageMagick | Vergleichstafel erprobt. In separaten Ausgabeordner schreiben und Maße, Alpha und Farberhalt stichprobenartig prüfen. |

## Generative Werkzeuge

| Aufgabe | Werkzeug | Stand und Prüfung |
|---|---|---|
| Stilrichtungen, Farbvarianten und Modellvorlagen | Bildgenerierung in ChatGPT | Vorschlag. Gleichen Bildaufbau vorgeben, Varianten vergleichen und Widersprüche zwischen Ansichten korrigieren. |
| Lokale Bildvarianten mit wiederholbaren Arbeitsschritten | ComfyUI | Kandidat. Hardware und Modellrechte prüfen, dann Workflow, Modellversion und Startwert sichern und erneut ausführen. |
| Grobe 3D-Form aus einem Einzelbild | TripoSR | Kandidat. Rückseite und Zeit bis zum bereinigten Modell prüfen. |
| Alternative 3D-Entwürfe aus Bildvorlagen | Hunyuan3D und TRELLIS | Kandidaten. Dieselbe Vorlage verwenden und Geometrie, Oberflächen, Speicherbedarf und Nacharbeit je Modellversion vergleichen. |

Vor der Auswahl eines lokalen Modells Betriebssystem, GPU, Grafikspeicher und
Nutzungsbedingungen für Software, Modellgewichte und Ergebnisse getrennt prüfen.
Für den Vergleich zählt die Zeit bis zum brauchbaren Spielobjekt einschließlich
Korrekturen, UVs, Material und Export. Bei einfachen Formen direktes Modellieren
als Vergleich einbeziehen.

## Tests und Auslieferung

| Aufgabe | Werkzeug | Stand und Prüfung |
|---|---|---|
| Spiellogik reproduzierbar prüfen | Godot im Headless-Modus | Erprobt für automatisierte Tests. Für Bildqualität zusätzlich grafisch starten. |
| Webexport lokal bereitstellen | Python 3 mit http.server | Erprobt für einfache statische Tests auf Loopback. Für besondere Header oder HTTPS den Zielbetrieb nachstellen. |
| Browser steuern, Bilder und Messdaten aufzeichnen | Node.js mit Playwright und Chromium | Erprobt für feste Kamerapunkte und Eingabefolgen. Browser und tatsächlichen Renderer protokollieren. |
| Lokale Auslieferung mit HTTPS und definierten Headern prüfen | nginx | Erprobt für Webtests. Antworten und Start im frischen Browserprofil kontrollieren. |

## Sprachproben

| Aufgabe | Erste Wahl | Stand und Prüfung |
|---|---|---|
| Eigene deutsche Figurenstimme entwerfen | Qwen3-TTS VoiceDesign und Base | Lokal auf CPU für kurze [Hörproben](PRAXIS.md#deutsche-sprachproben) erprobt. Ausdruck und Stimmkontinuität nach Gehör prüfen. |
