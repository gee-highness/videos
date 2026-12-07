# Asset request: dutch_colonial_house  (priority 1; shots 01,02,03,14 (hero))
Deliver to `assets/blender/dutch_colonial_house/`: `dutch_colonial_house.blend` (textures packed, under 60 MB), `dutch_colonial_house.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
5505 Farnam St, Dundee, Omaha: 1921 Dutch Colonial, stucco over brick, gambrel roof, symmetrical, corner lot, ~6,570 sq ft. Collect 6+ reference photos (Wikimedia Commons CC, listing photos) and match proportions; do not copy any photo's textures.
## Dimensions (metres) and rules
Bounding box X (width) 17.0 x Y (depth/length) 10.5 x Z (height) 9.5, tolerance 5 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `dutch_colonial_house`. Triangle budget (evaluated, with modifiers): 450,000.
## Build
Walls: stucco box 17.0x10.5 to eaves at 6.0 with 0.6 brick base course. Gambrel roof: eaves 6.0, knee 8.0 (inset 1.25 each side, lower pitch ~62deg), ridge 9.5 (upper ~20deg), 0.45 overhang with fascia, gutters, downspouts. Front (-Y) symmetrical 5 bays: centre door 0.91x2.04 with fanlight, pedimented portico 2.4x1.8 on two columns with 3 brick steps; two 6/6 double-hung windows each side (0.9x1.5, sill 0.9) ground floor, five on the second floor, full-width shed dormer with 3 windows. Louvred shutters on every window. Brick chimney east gable end 1.0x0.7 rising 1.3 above ridge with cap. Real window frames with mullions, sills, glazing (separate glass material), interior box behind glass so windows are never see-through to the back wall. Brass numbers, knocker, porch lantern socket (empty named 'porch_light'). Modelled with bevels everywhere (0.01-0.03).
## Materials
stucco (cream #D9C8A5, bump), brick base+chimney, roof shingle charcoal #3A3D45, white trim with chipped edges, shutters green #2F4A3A, door oxblood #5B1E1E wood, glass, brass. Use Poly Haven CC0 textures (white_stucco, brick_4, grey_roof_tiles, oak_wood_planks) with box projection; credit ids in LICENSE-NOTES.md.
## Animation and empties
None. Empties for lights: 'porch_light' (0.9,-1.7,2.1), 'win_L1','win_R1' at each ground-floor window centre inside the glass, 'chimney_smoke' at chimney cap.
## Extras
Provide variants as collections: day-lit windows OFF (default) and a custom property 'windows_lit' on the root controlling an emission material (0..1).
## Acceptance (the checker must pass, then eyeball)
`blender -b dutch_colonial_house.blend --python essay/blender/check_asset.py -- assets/blender-requests/dutch_colonial_house.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
