# UI-Grafiken herstellen und prüfen

Vorschlag für Symbole, Glyphen und Sprite-Atlanten.

1. Prüfe verwendete Komponenten, Schriften, Atlasdaten und Importe. Führe für jedes benötigte Element ID, Funktion, Zielgröße und vorhandene Varianten auf. Behalte Varianten mit eigenem Zweck wie besserer Lesbarkeit in kleinen Größen.
2. Trenne Symbol, Rahmen, Fokus und Status, wenn sie unabhängig wechseln. Zeichne variable Verbindungen aus den Layoutdaten. Setze Zahlen, Namen, Kosten, Übersetzungen und Tastenkürzel dynamisch. Prüfe auch bei festen Wortmarken den Übersetzungsbedarf.
3. Plane für einen Atlas Reihenfolge, leere Zellen und Abstände. Verwende bei Bilderzeugung die freigegebene Referenz und benenne die verlangten Einzelteile. Kontrolliere danach jedes Symbol und jedes Zeichen einschließlich benötigter Umlaute, Satzzeichen und Ziffern.
4. Prüfe echte Transparenz auf hellem und dunklem Grund. Miss Rechtecke am Originalbild. Prüfe bei Zielskalierung auf abgeschnittene Konturen und Pixel aus Nachbarzellen. Korrigiere fehlerhafte Einträge gezielt.
5. Lade die Grafik über den tatsächlichen Importweg. Prüfe jeden betroffenen Zustand in Originalgröße. Bei Zusammenlegung alle Verbraucher umstellen und vor dem Entfernen alter Dateien verbliebene Referenzen prüfen.
