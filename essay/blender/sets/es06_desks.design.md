# Design brief: es06 desks, map, board and calendars (shots 03, 03a, 03b, 08b, 09, 12a, 13, 13a)
Story job: Close, tactile inserts that fix one word each: the court (the conviction), the psychiatrist's desk (who she was), 'thirty years' on the calendar, 'French border' on the map, 'most wanted' on the notice board, 'November' on the calendar, the investigation file.
Discipline: Prop designer.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
All inserts at 1:1 scale. Court bench 3.8 x 1.5 x 1.6 m with a 4 m top and gavel block; desks 1.8 x 0.9 x 0.74 m; calendar page 0.44 x 0.62 m; map 1.1 x 1.5 m; cork board 1.4 x 1.0 m in a 1.5 x 1.1 m frame.

## 2. Elevation and massing
Court: panelling of 0.9 m slats, front panels of 0.7 x 1.1 m, a brass nameplate (blank). Doctor: bookcase 0.4 x 2.4 m, three framed blank diplomas. Calendar: 7 columns x 5 rows at 0.06 m, digits 1 to 31 (generic), 27 crossed with red strokes, ten flipped pages above. Board: five posters 0.33 x 0.42 m with a blank silhouette (head and shoulders, no features) and a red or blue header.

## 3. Materials and colour script
Dark oak with clear coat, green leather inlay, brass, felted paper (roughness 0.82), cork (strong bump), matte folders. Dominant warm wood against a cool wall; accent brass and the red marks.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. court bench and top
2. gavel, block and handle
3. closed folder
4. nameplate
5. microphone
6. water carafe
7. banker's lamp
8. empty judge's chair
9. panelling x11 slats
10. desk, leather inlay, legs
11. notepad and pen
12. mug
13. tissue box
14. 5 books
15. 3 blank diplomas
16. bookcase with 8 shelves
17. plant
18. blinds
19. wall calendar with 31 digits
20. 27 red strokes
21. ring marker
22. 10 flipped pages
23. road map: roads, river, border, towns, forest patches, creases, red pin
24. cork board with 5 posters, pins and string
25. open case file with 5 sheets and a round stamp mark
26. stamp
27. stack of 14 folders
28. second stack of 5
29. desk lamp glow
30. floor reflection

## 5. Lighting plan
One warm practical (the lamp) as the key with a cool window fill (12 to 20 W) and haze for a lit-in-a-room feel; calendars and the board have a cool softbox (40 to 70 W) and a warm kick.

## 6. Camera plan
03: 36 mm f/2.8 from above the bench (2.35 m), focus on the nameplate. 03a: 38 mm f/2.4. 03b and 12a: 60 mm f/2.8 frontal, 03b pulls out. 08b: 50 mm f/2 top-down, focus on the pin. 09: 60 mm f/2.8 frontal. 13: 44 mm f/2.2. 13a: 42 mm f/2.2 low.

## 7. Animation beats
Camera pushes only (5 to 14 percent), except 03b which pulls out so 'thirty years' feels long.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
