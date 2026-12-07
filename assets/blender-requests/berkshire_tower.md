# Asset request: berkshire_tower  (priority 1; shots 10,10b,06b)
Deliver to `assets/blender/berkshire_tower/`: `berkshire_tower.blend` (textures packed, under 60 MB), `berkshire_tower.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Kiewit Plaza, now Blackstone Plaza, 3555 Farnam St, Omaha: 15 storeys, ~210 ft (64 m), Berkshire HQ since 1962. Collect reference photos; model its real massing, window bays, ground-floor recess and rooftop penthouse. Keep it generic enough that no brand text appears.
## Dimensions (metres) and rules
Bounding box X (width) 38.0 x Y (depth/length) 24.0 x Z (height) 64.0, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `berkshire_tower`. Triangle budget (evaluated, with modifiers): 250,000.
## Build
Slab tower 38x24x64, 15 floors, regular window bays 1.8 wide, recessed ground floor with columns, rooftop mechanical penthouse 3.5 high with blank sign band, mullions and spandrels modelled (not just texture), podium or plaza steps. Window panes as separate instances so lit/unlit can vary: custom attribute 'lit' per window controllable by a seed.
## Materials
Curtain wall glass #20314A, spandrel #6E7885, concrete core, aluminium mullions; emission material for lit windows #FFB45A (about 35 percent lit by default, controllable by custom prop 'lit_fraction').
## Animation and empties
Roof beacon empty 'beacon' for a 1 Hz red blink.
## Extras
Front faces -Y.
## Acceptance (the checker must pass, then eyeball)
`blender -b berkshire_tower.blend --python essay/blender/check_asset.py -- assets/blender-requests/berkshire_tower.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
