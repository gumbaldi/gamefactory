# HUD und Menüs entwerfen

Vorschlag für eine Vorschau im echten Bildausschnitt. Zeige die wichtigsten Informationen über einer ruhigen und einer unruhigen Spielszene. Beschreibe, was zuerst auffallen muss, welche Handlung folgt und was bis zur Interaktion warten kann.

| Situation | Entwurf und Gegenprobe |
|---|---|
| Gefahr während des Spiels | Warnung neben der relevanten Anzeige platzieren. Bleiben Ziel, Gegner und Fluchtweg sichtbar? |
| Menü mit mehreren Zuständen | Fokus, Auswahl, Sperre und laufende Aktion getrennt darstellen. Kann der Fokus auf einer anderen Option liegen als die aktuelle Auswahl? |
| Andere Eingabegeräte | Aktive Belegung anzeigen. Fokusfolge, Zurück, Touch-Flächen und verdeckende Finger bei den unterstützten Eingabearten prüfen. |
| Wenig Platz | Kleinste Zielansicht, breite Zahlen, lange Übersetzung und vergrößerte Schrift kombinieren. Prüfen, ob Werte und Einheiten zusammenbleiben. |
| Bewegung und Farbe | Animation anhalten und Farbe entziehen. Bleiben Warnung, Fortschritt und Verfügbarkeit durch Text oder Form unterscheidbar? |

Beispiel für einen Heiltrank mit Bestand null. Das Symbol bleibt zur Orientierung sichtbar, die Zahl bleibt lesbar, der Fokusrahmen bleibt unabhängig von der Sperrmarkierung. Beim Aufheben eines Tranks wechselt die Verfügbarkeit ohne Layoutsprung. Prüfe auch den Rückweg nach Verbrauch.

Erst die nötigen [Grafikbausteine](ui-assets.md) ableiten, wenn diese Zustände bekannt sind.
