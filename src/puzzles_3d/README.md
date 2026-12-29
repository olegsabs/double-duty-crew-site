# Pictures of the 3D puzzles

Blender 5 as a Python module (`pip install bpy pillow`), Cycles on the processor, no graphics card needed.
The scenes stand on parts of our earlier films, which are not all in this repository. `DDC_3D` names a folder that holds:

    hero/     geo.py, studio.py, materials.py ... of the home film
    src/      house.py, common.py ... of the service scenes
    tex/      their textures, with game.png and sea.png of the room films
    room.py   the rooms of the home page's plan

| Script | Picture | Time on 4 cores |
|---|---|---|
| `walls.py` | puzzle 1: a piece of wall on a turntable, 13 angles, before and after the answer | 14 s each, 78 pictures |
| `five.py` | puzzle 3: the living room, wrong, right and the states between | 2 to 4 min each, 6 pictures |
| `sofa.py` | puzzle 4: a wall over an 84 inch sofa at one known scale | 1 min |
| `cut.py` | makes the site's files out of all of these | seconds |

    export DDC_3D=/path
    for k in concrete wood steel; do for s in ask answer; do python3 walls.py out/walls $k $s 0:72:6 820 24; done; done
    python3 five.py out/rooms 2000 32
    python3 sofa.py out/rooms/sofa.png 1600 40
    python3 cut.py out/walls out/rooms

Puzzle 2 uses the wardrobe model of its review (`../furniture_3d/`). `card-minutes.webp` is cut from that review's picture.
