# Design brief: es06 motorway, town street and car (shots 08, 08a, 12)
Story job: The hunt: a hatchback on a wet motorway at dusk ('Ninety minutes later, police found the getaway car'), then found abandoned in a small town street near the border (Couvin) and, in the low-priority shot 12, an empty police van on a street at dawn.
Discipline: Vehicle designer (the car) and city planner (the road and the street).
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Motorway: three lanes of 3.5 m (10.5 m), hard shoulders 3 m, guard rails at 6.9 m, lamps every 38 m alternating sides, a gantry at y = 62 with two blank green signs. Town street: carriageway 8 m, pavements 2 m, kerb 0.15 m, terraced houses 5 to 6 m wide, 9 to 10 m high, with a set-back of 6.2 m from the centre line. Car: 4.1 m long, 1.75 m wide, 1.47 m high, wheelbase 2.55 m, 0.62 m wheels (a generic hatchback, not a real model).

## 2. Elevation and massing
Houses: three floors, windows 1.0 x 1.5 m at 1.7, 4.7 and 7.7 m, shutters, doors 1.0 x 2.2 m, slate roof, chimney. Car side profile as a ten-point outline extruded 1.75 m, glass greenhouse, roof panel, pillars, bumpers, blank plate, tail lights 0.26 x 0.14 m.

## 3. Materials and colour script
Wet asphalt (roughness 0.15 with clear coat), road paint, brick (stretched bump) and painted render, slate roof, car paint with clear coat 1.0, tinted glass, black rubber tyres with a metal rim. Dominant dusk blue; accent sodium orange and tail-light red; contrast the wet road reflections.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. 3 lanes and 2 shoulders
2. lane dashes x120
3. edge lines
4. guard rails
5. guard posts x200
6. 14 lamps
7. gantry and 2 signs
8. 30 roadside trees
9. 4 hills
10. hatchback with 4 wheels and seats
11. tail lights
12. blank plate
13. mirrors
14. terraced houses x20 per side
15. lit windows
16. shutters x80
17. doors x20
18. steps and kerbs
19. street lamps x6
20. puddle patches x12
21. parked car with an open door
22. dawn van with a blue stripe
23. slate roofs
24. chimneys
25. door brass knobs
26. porch lights x12
27. wet reflections
28. haze
29. dusk sky
30. distant glow

## 5. Lighting plan
Dusk sky (0.9 to 1.0), sodium lamp points (500 W) on every post, tail lights as red points, a low warm area light for the horizon, haze 0.002 to 0.006 to catch the glare.

## 6. Camera plan
08: 60 mm f/3.2 behind the car at 1.9 m, the car drives away. 08a: 38 mm f/2.8, 1.35 m high, push 10 percent on the abandoned car. 12: 38 mm f/2.8 dawn.

## 7. Animation beats
08: the car accelerates away at 22 m/s while its wheels turn (rolling without sliding). Other shots: slow pushes.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
