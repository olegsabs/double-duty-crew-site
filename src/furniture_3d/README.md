# The 3D model of a furniture review

What the page loads: `src/static/furniture-reviews/3d/` (`page.js` opens the model, `viewer.js` is the built viewer with three.js, MIT) and
`src/static/furniture-reviews/<slug>-3d/` (one model, five pictures with the room's light). It stands first in the review, right under the title: a still poster shows at once,
then the script, the model and its pictures load side by side, without waiting for the rest of the page. Never by itself when the visitor saves data.

Order of work for a new piece:

1. `aria_scene.py`: the piece and the room in Blender. It stands on the room films' scene (`film/living/`: `roombase.py` and its neighbours), so run it from that folder.
   `python3 aria.py <out> 0 3840 2400 128 noblur redo` renders the cover.
2. `aria_bake.py <out> 1`: bakes light and colour apart for five groups of parts and saves `baked.blend`.
3. `export.py baked.blend raw.glb`, then `node pack.mjs raw.glb wardrobe.glb`: joins and packs the parts. Every door keeps its own zero point in a parent node: it turns about it.
4. `tex.py <bake dir> <out>`: wipes the grain off the light, puts the colour back, writes webp.
5. `npm install && npm run build`: the viewer.
6. Posters `<slug>-model-tall-1000`, `-model-wide-1300`, `-model-wide-2400`: screenshots of the viewer itself with the doors shut, so the model takes over without a jump.

A door is a named part: `SIDEDOOR-1`, `SIDEDOOR1` swing, `MFRAME0..2`, `MIRROR0..2`, `MBACK0..2` slide.

The vanity desk (`vanity_*`) goes the same way with its own scene, groups and viewer: `MOVE_D0..4` pull out, `MOVE_L`, `MOVE_R` swing, a tap on `MIRROR`
turns its light on and off. The light is a sixth picture (`glow`): what the mirror alone adds to the desk, baked with every other light out. "model" in `furniture_reviews.json` names the viewer
and the files of each review. Bake at full size only: in a quick bake at a quarter of the size the small parts of the rug and the plant come out black.

`haptics.js`: the light ticks under the finger while a door moves. Android uses the Vibration API. An iPhone gives a page only the tick of its
own switch, so unseen switches lie over the mirrors, the side cabinets and the button (drag method from the MIT package `vibration` by Ilyasse).
They must be there before the finger comes. The first quarter of a second of a pull is silent. iOS mutes haptics while an app records sound, a call included:
check on a real iPhone, outside a call. A desktop browser cannot show it.

A computer without a graphics chip draws 3D on its processor, which froze the page for seconds. There `page.js` keeps the poster and the button, and the model
opens on a press. Lab speed tests (Lighthouse) run on such machines, so their score speaks of the page and not of the model: judge the model by real phones.
In a browser test press the button, or pretend a chip: `page.addInitScript` that answers `getParameter(37446)` with another name.
