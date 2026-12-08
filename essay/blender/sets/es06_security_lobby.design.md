# Design brief: es06 security lobby, clock and hooks (shots 02, 06, 06a, 06b, 06c, 14)
Story job: Where the escape happens: a lobby with monitors and one automatic exit door that was already open. The clock (13:30) and the two identical jackets support 'meticulously planned' and 'very much alike'; the hooks come back at the end as the question to the viewer.
Discipline: Architect (interior) plus prop designer for the clock and the jackets.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Lobby 6 x 7 m, 3 m high. Staff desk along the left wall (0.8 x 3.2 m, 1.04 m high) with four monitors turned toward the exit; lockers (0.4 x 0.46 x 1.8 m) along the right wall; sliding glass exit 1.8 m wide in the back wall at x = 1.0; mat in front; bench; plant. 02 is a separate passage 3 x 5 m ending at a 0.8 m opening to daylight. Hooks: a 2.0 m rail at 1.75 m with three hooks, a bench under it.

## 2. Elevation and massing
Back wall 3 m with an opening 1.8 x 2.2 m framed in brushed steel; glass leaves 0.9 x 2.14 m (groups slideL, slideR, each moving 0.8 m); exit sign above (blank green). Clock 0.48 m diameter set at 13:30 (hour hand 45 degrees, minute hand 180 degrees), red second hand. Jacket: 0.5 x 0.2 x 0.62 m torso, 0.58 m sleeves, hood, two pockets, zip, hem rib; two identical pieces.

## 3. Materials and colour script
Dark polished stone floor (roughness 0.2, coat 0.45); painted walls; brushed steel frames; glass (tinted, thin); monitors with emissive screens (cyan and green abstract bars, no text); felted jackets. Dominant slate; accent bright daylight at the exit; contrast the pale jackets on a slate wall.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. staff desk and counter top
2. 4 monitors with stands
3. badge reader
4. tray
5. pen pot
6. 8 lockers with handles
7. bench
8. entrance mat
9. plant in a pot
10. exit sign
11. ceiling camera dome
12. 3 strip lights
13. info stand (blank)
14. sliding glass door leaves x2
15. steel door frame
16. clock face, ticks, 3 hands
17. hook rail
18. 3 hooks
19. 2 identical jackets
20. shoe tray
21. bench under the rail
22. outside: car park, hedge, grass
23. daylight spill on the floor
24. dust haze
25. skirting
26. door tracks
27. glass reflections
28. wall paint
29. ceiling panels
30. floor reflections of the exit

## 5. Lighting plan
Lobby: cool strips (90 W) and a strong daylight area light at the exit (900 W, 2.4 m), world sky 2.4 for the bright outside. Clock and hooks shots: cool key (160 W) from the left, warm kick (25 W) from the right. 14: a low warm evening sun (900 W, 1500 K feel) from an open door at the right, cool fill, long shadows.

## 6. Camera plan
06: 27 mm f/3, focus on the monitors, push 10 percent. 06a: 70 mm f/2, focus on the face, push 5 percent, background bokeh from distant tubes. 06b: 38 mm f/2.4, push 8 percent. 06c: 30 mm f/3.2, frontal on the exit, pull-out. 02: 27 mm, from low, a 32 percent push through the doorway. 14: 34 mm, hold.

## 7. Animation beats
06a: the second hand sweeps (one turn a minute). 06c: the exit doors slide open (0 to 0.8 m each way, smoothstep) so 'already open' is seen. 02: the push through the doorway is the reveal. 14 holds, then the sign-off.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
