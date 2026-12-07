# Asset request: gold_coin  (priority 2; shots 09,09b,09c,12)
Deliver to `assets/blender/gold_coin/`: `gold_coin.blend` (textures packed, under 60 MB), `gold_coin.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Generic gold coin, 24 mm diameter x 2 mm, reeded edge, no real national or mint markings (decorative stars and a ring only).
## Dimensions (metres) and rules
Bounding box X (width) 0.024 x Y (depth/length) 0.024 x Z (height) 0.002, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `gold_coin`. Triangle budget (evaluated, with modifiers): 3,000.
## Build
Reeded edge (100 grooves), raised rim, embossed star in the centre; light bevels. Provide gold_coin and silver_coin variants (second collection 'silver_coin').
## Materials
Gold metal #D9A83B and silver #C9CDD3, roughness 0.25-0.4 with micro scratches and fingerprints in the roughness; origin at the coin's centre on its lower face.
## Animation and empties
None.
## Extras
Instancing-friendly: single mesh, one material.
## Acceptance (the checker must pass, then eyeball)
`blender -b gold_coin.blend --python essay/blender/check_asset.py -- assets/blender-requests/gold_coin.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
