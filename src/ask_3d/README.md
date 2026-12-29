# Pictures of the request form

`pieces.py` models and renders every thing on the tiles (Blender as a Python module, `bpy`). It uses the room kit of the
films (`room.py`, textures), which is kept outside this repository. Run it next to that kit:

    PX=640 python pieces.py OUT 24 bed wardrobe crib

`cut.py` turns the renders into site pictures: 400x340 for a tile (`<name>-1.webp`) and 1000x850 for the wide screen
(`<name>-1-l.webp`). A changed picture gets a new number in its name, because browsers keep the old file.
