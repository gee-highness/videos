# Asset request: town_house_kit  (priority 2; shots 12c,06)
Deliver to `assets/blender/town_house_kit/`: `town_house_kit.blend` (textures packed, under 60 MB), `town_house_kit.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Small Midwest town: 6 modular gabled houses (Colonial, bungalow, Tudor, foursquare) for background use, plus church steeple.
## Dimensions (metres) and rules
Bounding box X (width) 10.0 x Y (depth/length) 8.0 x Z (height) 9.0, tolerance 30 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `town_house_kit`. Triangle budget (evaluated, with modifiers): 60,000.
## Build
6 houses as separate collections inside 'town_house_kit' (each ~8-12 m wide, 7-9 m tall), plus 'church_steeple' (6x10x20). Lit windows controlled by custom prop 'lit'. Low-mid detail: bevelled forms, simple roofs, chimneys, porches.
## Materials
Stucco, clapboard, brick, shingle in muted palettes with texture; window glow emission.
## Animation and empties
None.
## Extras
Collections named house_01..house_06 and church_steeple; dims tolerance is large (set of different houses).
## Acceptance (the checker must pass, then eyeball)
`blender -b town_house_kit.blend --python essay/blender/check_asset.py -- assets/blender-requests/town_house_kit.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
