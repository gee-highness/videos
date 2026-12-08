# Design brief: es06 prison exterior and gate (shots 07, 07a, 10)
Story job: 10: the scale and quiet of a modern complex at dusk ('Here's the awkward part. This is a high-tech prison, opened in twenty twenty-two'). 07 and 07a: the waiting car at the gate, seen from far and from behind (low-priority shots).
Discipline: City planner for the complex; vehicle designer for the car.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Compound 150 x 290 m inside a 5 m perimeter wall, four 12 m corner towers with lit cabs and searchlights. Eight living blocks, each 46 x 14 x 13 m in two columns, courtyards (42 x 12 m lawns), a front entrance building 44 x 8 x 8 m, a car park 120 x 26 m with 48 cars and lit lamps. Gate: sliding steel gate 6 x 4.4 m in a 5 m wall, guard post 3.2 x 2.4 x 3.2 m.

## 2. Elevation and massing
Blocks: 13 m high with four floors of lit window strips (3 m wide, 1 m high, 5.4 m pitch), flat roof plant 0.6 m. Wall 5 m. Light poles 8 m with sodium heads.

## 3. Materials and colour script
Concrete (roughness 0.62, bump 0.3), painted steel, lit windows (emissive amber), wet asphalt in the car park, lawns. Dominant cool dusk blue; accent warm windows; contrast the coral dusk horizon.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. 8 blocks
2. window strips x200 (random 18 percent dark)
3. 8 courtyards
4. 4 towers with lit cabs
5. 4 searchlight spots
6. perimeter walls x4
7. entrance building with lit glazing
8. 48 parked cars
9. 6 car-park lamps
10. paving
11. lawns
12. roof plant
13. gate leaves
14. gate bars x7
15. guard post and lit window
16. lamp posts x4
17. fence posts x5
18. the hatchback with lights on
19. road
20. haze
21. dusk sky gradient
22. ground plane
23. skirts of light on wet asphalt
24. tail-light glow
25. guard post light spill
26. gate shadow lines
27. wall coping
28. road markings
29. kerb
30. distant glow

## 5. Lighting plan
Dusk sky gradient (strength 1.5) with a warm horizon, a cool top area light for fill (70,000 W, 300 m), searchlight spots, amber windows, low haze (0.0012).

## 6. Camera plan
10: 36 mm, f/22 (everything sharp), from (0, -330, 175) looking at (0, 5, 0); a pull-out ends on the full complex. 07: 60 mm f/3.2 from the right, hold. 07a: 70 mm f/2.4, rear three-quarter of the car.

## 7. Animation beats
10: a slow pull-out (crane back) revealing the whole complex. 07 and 07a: slow pushes; the tail lights are the only red.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
