# Create and check UI graphics

Proposal for symbols, glyphs and sprite atlases.

1. Check the components, fonts, atlas data and imports in use. For each required element, list ID, function, target size and existing variants. Keep variants that have their own purpose, such as better legibility at small sizes.
2. Separate symbol, frame, focus and state when they change independently. Draw variable connections from the layout data. Set numbers, names, costs, translations and key shortcuts dynamically. Also check the translation need for fixed word marks.
3. For an atlas, plan order, empty cells and spacing. When generating images, use the approved reference and name the required individual parts. Then check every symbol and every character, including required umlauts, punctuation and digits.
4. Check real transparency on light and dark backgrounds. Measure rectangles on the original image. At the target scaling, check for clipped outlines and pixels from neighboring cells. Correct faulty entries specifically.
5. Load the graphic through the actual import path. Check each affected state at original size. When merging, switch all consumers over and check for remaining references before removing old files.
