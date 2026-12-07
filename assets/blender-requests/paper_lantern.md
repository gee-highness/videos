# Asset request: paper_lantern  (priority 2; shots 12b,12c)
Deliver to `assets/blender/paper_lantern/`: `paper_lantern.blend` (textures packed, under 60 MB), `paper_lantern.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Floating sky lantern: rice-paper envelope ~0.4 wide x 0.5 high with a bamboo ring base and small flame.
## Dimensions (metres) and rules
Bounding box X (width) 0.4 x Y (depth/length) 0.4 x Z (height) 0.55, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `paper_lantern`. Triangle budget (evaluated, with modifiers): 8,000.
## Build
Paper body with subtle fold creases, wire ring at the bottom, small candle block, flame mesh. Paper has subsurface translucency.
## Materials
Emissive rice paper #F6C56B (strength driven by custom prop 'glow' 0..20), bamboo ring, small flame emissive white-orange.
## Animation and empties
Provide a 96-frame loop 'sway' (gentle pendulum 2 degrees and slow spin 15 degrees).
## Extras
Origin at the base ring centre.
## Acceptance (the checker must pass, then eyeball)
`blender -b paper_lantern.blend --python essay/blender/check_asset.py -- assets/blender-requests/paper_lantern.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
