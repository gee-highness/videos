# Design brief: es06 visiting room and clothes (shots 01b, 04, 04a, 04b, 05, 05a)
Story job: Show where it happened: a plain private room where nobody is watching. The clothes tell the story without a person: two folded piles (05), a grey prison sweatshirt left on a chair (05a), a pale hooded jacket over a chair (01b). Never show a face or a child.
Discipline: Interior designer.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Room 3.5 x 4.5 m, 2.6 m high. Door on the left wall at y = 1.1 (0.91 x 2.04 m, glass slit). Window 1.3 x 1.2 m on the right wall at y = 2.9 with blinds. Table 1.2 x 0.8 x 0.75 m at the centre; four chairs (seat 0.45 m), two pulled out. Camera positions: 04 at the door corner (-0.6, -0.1, 1.55); 04a low at (0.1, 0.9, 0.95); 04b at (1.1, 2.5, 1.3) facing the door.

## 2. Elevation and massing
Door and frame as in the corridor brief. Ceiling light panel 1.2 x 0.6 m. Wall clock 0.32 m, camera dome in a corner, cork notice board 0.7 x 0.5 m (blank), child's drawing (coloured blocks, no figures) on the back wall, water cooler, bin, toy box, plant.

## 3. Materials and colour script
Pale green-grey painted walls; light laminate table top; vinyl floor (roughness 0.3, coat 0.4); fabric chairs in slate blue plastic; clothes in felted fabric (roughness 0.92, strong bump) in grey (0.2), pale stone (0.62, 0.58, 0.5) and coral (0.78, 0.26, 0.17) as the story colour. Dominant: pale grey-green; accent: warm window light; contrast: the coral pile.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. table
2. 4 chairs (2 pulled out)
3. 3 paper cups
4. a sheet of paper
5. wall clock
6. camera dome
7. cork board (blank)
8. child's drawing (coloured blocks)
9. water cooler with jug
10. waste bin
11. toy box with 2 balls
12. plant in a pot
13. window blinds (7 slats)
14. window frame
15. ceiling light panel
16. door with glass slit
17. door lever
18. grey sweatshirt (draped)
19. pale hooded jacket (draped)
20. grey folded pile (4 layers)
21. coral folded pile (4 layers)
22. skirting and door frame
23. chair uprights and legs
24. table legs x4
25. blind rail
26. paper tray
27. floor reflections
28. wall scuffs
29. dust in the window beam
30. light spill on the floor

## 5. Lighting plan
Daylight from the window (95 W area, 1.4 m, 4,500 K warm) as the key, a dim cool ceiling panel (26 W) as fill, world light low (0.22) so the room stays dusk-slate; thin haze (0.005) shows the window beam.

## 6. Camera plan
04: 26 mm f/3, push right (pan) 10 percent. 04a: 38 mm f/2.4 low, push 12 percent, focus on the pulled-out chair. 04b: 40 mm f/2.4, push 8 percent on the closed door. 05: 38 mm f/2.6 over the table, push 10 percent. 05a: 36 mm f/2.4, hold. 01b: 36 mm f/2.4, push 7 percent.

## 7. Animation beats
Camera moves only; one idea per picture. The hold on 05a lets the line 'The girl stayed behind' land.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
