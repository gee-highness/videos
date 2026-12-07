# Asset request: vault_door  (priority 1; shots 04)
Deliver to `assets/blender/vault_door/`: `vault_door.blend` (textures packed, under 60 MB), `vault_door.glb`, `preview_front.png`, `preview_34.png`, `preview_detail.png` (1920x1080 Cycles stills, neutral grey studio light), `LICENSE-NOTES.md` (every texture/reference id and licence).
## Real-world basis
1950s-60s Midwest bank vault: round steel door ~1.6 m diameter, 0.4 m thick, hinge pillar, locking bolts, combination dial, wheel handle. Look at reference photos of mid-century vault doors.
## Dimensions (metres) and rules
Bounding box X (width) 3.0 x Y (depth/length) 1.2 x Z (height) 2.2, tolerance 10 percent per axis. Front faces -Y, up is Z, origin on the ground at the footprint centre, scale applied (1,1,1), scene units metric, scale 1.0. All meshes inside ONE collection named `vault_door`. Triangle budget (evaluated, with modifiers): 200,000.
## Build
Door disc 1.6 dia x 0.4 thick with raised concentric rings, ring of 8 locking bolts 0.12 dia, central brass dial with graduated tick marks, spoked wheel handle (5 spokes, brass), two hinge arms with large pins, door frame torus (major 1.55, minor 0.14) set in a concrete/steel wall slab 3.0 wide x 2.2 high x 0.9 thick with the circular opening, inside a short bolt-receiving collar. Door can open to 68 degrees.
## Materials
Brushed steel (anisotropic highlight, scratches, fingerprints), brass (dial, handle), blued-steel bolts, concrete wall. No text, numerals only on the dial.
## Animation and empties
Armature or pivot empty 'hinge' at the hinge pillar; door is a child; provide a 36-frame action 'open' (0 to 68 degrees: 1 deg anticipation, ease out, 2 deg overshoot and settle at frame 36) at 24 fps.
## Extras
Origin at floor centre in front of the door; camera looks along +Y.
## Acceptance (the checker must pass, then eyeball)
`blender -b vault_door.blend --python essay/blender/check_asset.py -- assets/blender-requests/vault_door.json` exits 0; every material has real texture or procedural detail (no flat colour); bevels on visible edges; no stray objects outside the collection; looks right from the three preview angles; no logos or readable brand text.
