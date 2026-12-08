# es07 and es08 on the laptop
Same commands as es06 (see projects/es06/blender/README.md), with the project id:
```
blender -b --factory-startup --python essay/blender/animate.py -- --project es07 final
blender -b --factory-startup --python essay/blender/animate.py -- --project es08 final
```
(or `animate-all.ps1 -Project es07`). Scenes: projects/<id>/blender/stills/ (sets.py, parts.py, shots.py, motion.py). Design briefs: essay/blender/sets/es07_phones.design.md, es08_supermarket.design.md.
Cloud previews were Cycles only; first Eevee look is on the laptop, so check the first drafts (`draft` mode) for exposure.
