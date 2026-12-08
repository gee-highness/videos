# Design brief: es06 control room (shots 10a, 11)
Story job: The awkward part: a high-tech room and an empty chair. The screens are all working; nobody is looking. 'A union leader says more human control could have stopped it.'
Discipline: Interior designer.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Room 6 x 5.5 m, 2.9 m high. Five desk segments on a 2.3 m radius arc (1.25 x 0.8 m tops at 0.74 m), each with a monitor (0.5 x 0.3 m) and keyboard; video wall of eight screens (1.4 x 0.82 m) on the back wall in two rows; wall keypad; key cabinet; a chair at (0.3, 1.9) turned away (10a) or pushed back at 130 degrees (11).

## 2. Elevation and massing
Back wall 2.9 m; screens from 1.75 to 2.56 m; desk front panels 0.72 m; ceiling strips 2.4 m long, dimmed. Chair: five-star base with casters, gas lift, 0.5 m seat, 0.62 m back.

## 3. Materials and colour script
Dark carpet tile; dark painted walls; matte black plastics; emissive screens at modest strength so they do not blow out; fabric chair. Dominant deep blue-black; accent cyan and green screen glow; contrast one amber screen.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. 5 desk segments
2. 5 monitors
3. 5 keyboards
4. 5 mice
5. video wall x8 with floor-plan strokes and door-state dots
6. headset
7. desk phone
8. cold coffee mug
9. office chair (guard)
10. wall keypad
11. key cabinet
12. ceiling strip lights x2
13. ceiling
14. carpet
15. cable runs
16. wall paint
17. screen bezels
18. stands
19. status dots red and green
20. desk edge trim
21. chair casters x5
22. chair arms
23. chair gas lift
24. glow haze
25. reflection on the desk
26. screen light spill
27. wall panel
28. door
29. vents
30. skirting

## 5. Lighting plan
Almost only the screens: cyan area light (55 W, 4 m) from the video wall, cool dim ceiling strips (8 W), thin cyan haze (0.012). The room should look cold and abandoned.

## 6. Camera plan
10a: 24 mm f/3.5, 1.55 m high from the back of the room, push 8 percent. 11: 34 mm f/2.2 low and close to the chair, focus on the chair, slow move away (push -7 percent).

## 7. Animation beats
Camera only. The empty chair is the whole shot.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
