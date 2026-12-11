# es02 3D sets (Blender)
Every picture in es02 is a render of a small stylised 3D set built in code (`scenes.py`), so there are no photo credits and no real people.
Setup (any machine): `python3.13 -m venv bv && bv/bin/pip install bpy numpy pillow`
Render: `ES02_OUT=<dir> bv/bin/python scenes.py all 1080 1920 48` (or shot ids, e.g. `01,06`), then grade to JPG: `bv/bin/python post.py <dir> ../img`.
Shot 02 reuses 01. Shot 13 is the letter. Edit a scene function and re-render only that id.
