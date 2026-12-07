# Asset request: flip_phone  (priority 2; shots 07,07b,07c)
Deliver to `assets/blender/flip_phone/`: `flip_phone.blend` (textures packed, under 60 MB), `flip_phone.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Generic 2010s clamshell flip phone, no brand, no readable text.
## Dimensions (metres) and rules
Bounding box X (width) 0.052 x Y (depth/length) 0.105 x Z (height) 0.018, tolerance 8 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `flip_phone`. Triangle budget (evaluated, with modifiers): 40,000.
## Build
Two halves with hinge barrel, keypad (12 keys + d-pad), small external display, inner screen, speaker grille, charging port, chamfers.
## Materials
Matte dark-grey plastic, rubber keys, glass, screen emissive (custom prop 'screen' 0..3).
## Animation and empties
Hinge empty 'hinge'; action 'close' 12 frames: 0 to 0 degree with 4 degree overshoot spring settle.
## Extras
Closed by default, origin at the hinge base on the desk plane.
## Acceptance (the checker must pass, then eyeball)
`blender -b flip_phone.blend --python essay/blender/check_asset.py -- assets/blender-requests/flip_phone.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
