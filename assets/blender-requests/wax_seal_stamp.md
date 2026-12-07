# Asset request: wax_seal_stamp  (priority 3; shots 11b)
Deliver to `assets/blender/wax_seal_stamp/`: `wax_seal_stamp.blend` (textures packed, under 60 MB), `wax_seal_stamp.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Brass seal stamp 0.06 dia handle and a red wax seal blob.
## Dimensions (metres) and rules
Bounding box X (width) 0.04 x Y (depth/length) 0.04 x Z (height) 0.09, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `wax_seal_stamp`. Triangle budget (evaluated, with modifiers): 12,000.
## Build
Turned brass handle with wooden grip, circular emblem of abstract pattern (no letters); a second object: wax puddle with an embossed ring impression.
## Materials
Brass, dark wood, deep-red wax #6B0F10 with subsurface.
## Animation and empties
Action 'press': stamp lowers 0.03 m over frames 0-12, holds 6, lifts over 12 with wax squash via shape key 'pressed'.
## Extras
None.
## Acceptance (the checker must pass, then eyeball)
`blender -b wax_seal_stamp.blend --python essay/blender/check_asset.py -- assets/blender-requests/wax_seal_stamp.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
