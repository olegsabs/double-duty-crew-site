# The leaf wall

The interactive scene of the wallpaper guide: a corner where the pattern does not meet, a knife, five leaves to lay over the joints. Words and the section: `src/leaf_wall.py`.
Files of the page: `src/static/leaf-wall/`, style: `src/static/leaf-wall.css`. The pattern is our own, drawn by code: never put a photo of a client's wallpaper in its place.

Order of work (each step writes into `out/`, which is not kept here):

1. `node export.cjs`: `paint.js` is the painter (gouache strokes along the veins), `wall.js` lays out the two walls, the joints that miss, the offcut with its holes and the five pieces.
   It writes the wall, the sheet, the pieces and `meta.json` (where a piece lies, where it goes, its outline for the knife). Needs Playwright.
2. `python3 scene.py 1`: the room in Blender (`pip install bpy`), bakes its light, writes `room.glb`. About 20 minutes on 4 cores; `0.2` for a quick look, `1 look` for one picture.
3. `python3 knife.py`: the utility knife.
4. `python3 tex.py OUT_DIR`, `node pack.mjs out/room.glb OUT_DIR/room.glb flat`, `node pack.mjs out/knife.glb OUT_DIR/knife.glb`, and copy `out/meta.json`.
5. `npm install && npm run build`: the viewer.
6. Posters `poster-tall.webp`, `poster-wide.webp`: screenshots of the viewer itself.

A joint is a pair of leaves in `broken()` cut by the seam; a piece must cover both cuts (`PIECES`, `ZONES`). After any change to the layout look at the wall with all five pieces on.
