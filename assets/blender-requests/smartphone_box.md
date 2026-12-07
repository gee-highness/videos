# Asset request: smartphone_box  (priority 3; shots 07c)
Deliver to `assets/blender/smartphone_box/`: `smartphone_box.blend` (textures packed, under 60 MB), `smartphone_box.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Unbranded glossy white rectangular phone box, 0.16 x 0.08 x 0.02, no text or logos, with a thin sleeve.
## Dimensions (metres) and rules
Bounding box X (width) 0.08 x Y (depth/length) 0.16 x Z (height) 0.02, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `smartphone_box`. Triangle budget (evaluated, with modifiers): 3,000.
## Build
Sleeve over a box, matte finish, hairline seam.
## Materials
Satin white paper #EFEFEF with subtle paper grain and one thin blue stripe.
## Animation and empties
None.
## Extras
None.
## Acceptance (the checker must pass, then eyeball)
`blender -b smartphone_box.blend --python essay/blender/check_asset.py -- assets/blender-requests/smartphone_box.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
