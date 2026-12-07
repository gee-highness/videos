# Asset request: cadillac_xts_2014  (priority 1; shots 06,06b (hero vehicle))
Deliver to `assets/blender/cadillac_xts_2014/`: `cadillac_xts_2014.blend` (textures packed, under 60 MB), `cadillac_xts_2014.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
Cadillac XTS 2014 (Buffett's reported daily driver). Spec (confirm on manufacturer sheet): length 5.14, width 1.86 (no mirrors), height 1.50, wheelbase 2.84. Use blueprint reference plates (top/side/front/rear) set up in Blender; no badges, no logos, blank plates.
## Dimensions (metres) and rules
Bounding box X (width) 1.86 x Y (depth/length) 5.14 x Z (height) 1.5, tolerance 3 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `cadillac_xts_2014`. Triangle budget (evaluated, with modifiers): 600,000.
## Build
Body from subdivision/surface lofting with true panel gaps, door cut lines, shut lines, hood and trunk seams, fender arches, bumper covers, grille mesh (badge-less), headlamp and tail lamp housings with inner detail, mirrors, door handles, wipers, window trim, B/C pillars, roof. Interior simplified but present (seats, dashboard, wheel) visible through tinted glass. Wheels: 18in alloy (0.68 diameter with tyre) as separate objects with brake discs and calipers; wheels rotatable about their axle. Suspension travel empties. Ride height ground clearance 0.15.
## Materials
Car paint with clearcoat, metallic flake and orange-peel bump (colour default dark grey #3E4249, exposed as a Color input); chrome; tinted glass; rubber tyres with sidewall relief; black trim; light materials (head/tail) emissive with 'lamps_on' custom prop (0..1) driving emission. Tail lamps as a vertical light bar.
## Animation and empties
Wheels: 4 objects named wheel_FL/FR/RL/RR with origins at hub centres. Empty 'ground_contact' at the base. Driver-ready: steering of front wheels via custom prop 'steer' (degrees).
## Extras
Front faces -Y. Windows tinted but not black. Plates blank white.
## Acceptance (the checker must pass, then eyeball)
`blender -b cadillac_xts_2014.blend --python essay/blender/check_asset.py -- assets/blender-requests/cadillac_xts_2014.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
