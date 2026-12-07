# Handoff: build the requested assets with Claude Code + Blender MCP (laptop)
Setup: clone this repo, `git checkout claude/tender-lovelace-ezbn37`, start Blender with the Blender MCP add-on connected, then start Claude Code in the repo.

## Paste this into Claude Code (change ASSET to the file name, e.g. dutch_colonial_house)
```
Read assets/blender-requests/ASSET.md and ASSET.json, docs/DESIGN.md and essay/blender/dims.py. Using the Blender MCP:
1. Gather reference first: search Wikimedia Commons and free sources for real photos and blueprints named in "Real-world basis"; set them up as reference plates in Blender (never copy photo textures into the model; use CC0 textures from Poly Haven via essay/blender/assets.py or procedural materials).
2. Block out at real scale in metres, checking proportions from front, side and top against the references. Show me a viewport screenshot and ask me to confirm the blockout before detailing.
3. Detail, bevel, texture and light to the spec's Build, Materials and Animation sections. Everything in ONE collection named exactly as the spec's "collection". Front faces -Y, up Z, origin on the ground at the footprint centre, transforms applied, metric units.
4. Render three 1920x1080 Cycles previews (front, three-quarter, detail) on a neutral grey studio light.
5. Save to assets/blender/ASSET/: ASSET.blend (textures packed, under 60 MB), ASSET.glb, the three preview PNGs, LICENSE-NOTES.md listing every reference and texture id with licence.
6. Run: blender -b assets/blender/ASSET/ASSET.blend --python essay/blender/check_asset.py -- assets/blender-requests/ASSET.json   and fix until it exits 0.
7. Update the status in assets/blender-requests/REQUESTS.md to "delivered", commit on this branch and push.
Quality bar: it must look like it was modelled by a studio artist from real references, not generated: correct proportions, bevelled edges, textured and worn materials, no flat colours, no logos or readable brand text.
```
Order of work: the priority column in REQUESTS.md (1 first). One asset per Claude Code session keeps context small.

## What happens after
`kit.load_local("ASSET")` (essay/blender/kit.py) instances the collection into any set. I will then build the set briefs around your delivered assets, so keep the collection and empty names exactly as the spec says.
