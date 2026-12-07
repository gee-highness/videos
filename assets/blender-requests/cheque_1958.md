# Asset request: cheque_1958  (priority 3; shots 03c)
Deliver to `assets/blender/cheque_1958/`: `cheque_1958.blend` (textures packed, under 60 MB), `cheque_1958.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Generic 1958 bank cheque, 0.178 x 0.076 m, typed '31,500.00' and 'Thirty-one thousand five hundred dollars', signature as a scribble, no real bank name.
## Dimensions (metres) and rules
Bounding box X (width) 0.076 x Y (depth/length) 0.178 x Z (height) 0.001, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `cheque_1958`. Triangle budget (evaluated, with modifiers): 2,000.
## Build
Slightly curled plane, perforated edge.
## Materials
Pale blue-green safety paper with texture.
## Animation and empties
None.
## Extras
Typed numerals must be crisp at macro distance (4k texture).
## Acceptance (the checker must pass, then eyeball)
`blender -b cheque_1958.blend --python essay/blender/check_asset.py -- assets/blender-requests/cheque_1958.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
