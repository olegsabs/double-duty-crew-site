# Memory wall film

How ten oak frames get onto a wall: one take, 491 frames at 24 fps (0..490). Not part of the site build.

- `memwall.py`: the frames, the screws, the tape, the room, the motion table, the camera.
  `python3 memwall.py <out> <a:b:step> [w h spp] [gpu] [jpg] [tall]`; `tall` is the upright picture for phones (864 x 1080).
- `make_tex.py`: makes `tex/` (oak sheet, tape blade, photos). Its results are committed; run it only to change them.
- Shared code comes from the room films (`film/living/`, commit 077af627). `DD_ROOMS` = that folder if it is not next door;
  `DD_SRC`, `DD_TEX` as for the room films.
- Before a render: `PYTHONPATH=. python3 $DD_ROOMS/check_room.py memwall hit` (and `memwall tall`). Expected output: only the
  laser line touched by three frames' top edges, and the lens close to the laser and to the screws in the first shot.

Frame sizes and places are the page's own (`src/memory_wall.py`, "Mixed", ten frames). Not confirmed by a real order yet, one
constant each: `DEPTH` 32 mm, `MAT_T` 1.4 mm, `GLAZE` (acrylic; `DD_GLAZE=0` takes it out).
The photos are free stock pictures (Unsplash, Pexels): never call the people our clients.
