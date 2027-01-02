# Pictures of the room of the week

`render.py` builds room number one (an empty living room after a move) and renders every job of the game alone in it; `cut.py` turns
the renders into see-through layers, `src/static/room-week/`. What `DDC_3D` must hold: `../puzzles_3d/README.md`.

    export DDC_3D=/path
    python3 render.py out/look 720 12 before,after     # a quick look, 15 seconds
    python3 render.py out/final 1200 48                # 13 layers, about 15 minutes on 4 cores
    python3 cut.py out/final check.png

A new room: a new class next to `Week`, its own `LAYERS`, and the same names in `src/room_week.py` and `static/rw.js` (`layers()`).
