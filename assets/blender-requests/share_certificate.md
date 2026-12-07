# Asset request: share_certificate  (priority 2; shots 08b)
Deliver to `assets/blender/share_certificate/`: `share_certificate.blend` (textures packed, under 60 MB), `share_certificate.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Generic 1940s engraved share certificate, 0.28 x 0.215 m, a 'CERTIFICATE OF SHARES' style with decorative border, no real company name; text is allowed as fictional placeholder 'FIRST SHARES'.
## Dimensions (metres) and rules
Bounding box X (width) 0.215 x Y (depth/length) 0.28 x Z (height) 0.001, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `share_certificate`. Triangle budget (evaluated, with modifiers): 2,000.
## Build
Plane with slight curl, 2 fold lines, engraved border and vignette texture (4k, authored in Blender via geometry nodes or a drawn image), embossed seal circle.
## Materials
Cream paper #F3E9CC with green engraved tint, ink black, slight edge wear.
## Animation and empties
None.
## Extras
Texture 4096 max, packed.
## Acceptance (the checker must pass, then eyeball)
`blender -b share_certificate.blend --python essay/blender/check_asset.py -- assets/blender-requests/share_certificate.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
