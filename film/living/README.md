# Living room film v2

Replaces the room films in `film/rooms/` (rejected 2026-12-26: parts fell from the ceiling in one flat view).
One take, 414 frames at 24 fps. Storyboard: shared folder `handyman/rooms-film/v2/storyboard.md`.

- `physics.py`: how every part moves (speed curves, bolt pitch and turns, stops). Plain Python; run it to print the table and check the laws.
- `living.py`: the room, the parts, the light, the camera. `python3 living.py <out> <a:b:step> [w h spp] [gpu] [jpg]`
- `check.py hit`: before a render: no part goes through another, none changes size, none hangs still in the picture.
- `corner.py`, `house.py`, `common.py`, `tvmodel.py`, `entry.*`, `run.py`: copies of the service scenes' sources (repair v2, tvwall). `tvmodel.py` has two changes: the lag bolt's real pitch (9 threads to the inch) and a calmer sunset on the screen.

Needs the home film's sources, `DD_SRC` (v2.1 `src/`), and the walnut scans, `DD_TEX`. Not part of the site build.

`tall` renders the upright picture for phones (864 x 1080) from the same camera places with a longer lens; `python3 check.py tall` checks it.

Other rooms: `roombase.py` is the shared room (walls, window, sun, dusk, camera, command line), one file per room on top of it
(`beauty.py`, `nursery.py`, `two.py`, `teen.py`), `python3 check_room.py beauty hit` checks a room.
