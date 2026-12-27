# The 3D model of a furniture review

What the page loads: `src/static/furniture-reviews/3d/` (`page.js` opens the model, `viewer.js` is the built viewer with three.js, MIT) and
`src/static/furniture-reviews/<slug>-3d/` (one model, five pictures with the room's light). Nothing of it loads until the model is asked for.

Order of work for a new piece:

1. `aria_scene.py`: the piece and the room in Blender. It stands on the room films' scene (`film/living/`: `roombase.py` and its neighbours), so run it from that folder.
   `python3 aria.py <out> 0 3840 2400 128 noblur redo` renders the cover.
2. `aria_bake.py <out> 1`: bakes light and colour apart for five groups of parts and saves `baked.blend`.
3. `export.py baked.blend raw.glb`, then `node pack.mjs raw.glb wardrobe.glb`: joins and packs the parts. Every door keeps its own zero point in a parent node: it turns about it.
4. `tex.py <bake dir> <out>`: wipes the grain off the light, puts the colour back, writes webp.
5. `npm install && npm run build`: the viewer.

A door is a named part: `SIDEDOOR-1`, `SIDEDOOR1` swing, `MFRAME0..2`, `MIRROR0..2`, `MBACK0..2` slide.
