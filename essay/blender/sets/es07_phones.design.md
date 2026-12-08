# Design brief: es07 phones, rooms, regulator, parliament and the map (all 22 pictures)
Story job: Show the UK under-16 social media ban without a single child, face or logo: a dark bedroom and a glowing phone (the ban's subject), generic app icons on phones, the regulator's desk, school and music (what stays), age-check frames, banknotes (the fine), the podium and committee room (law), Australia on a map and a door left ajar (the catch).
Discipline: Production designer with a prop designer (interior, product and graphic design).
Real-world basis: Facts from projects/es07/research.md: ban from May, Ofcom list, exemptions (messaging, music streaming, education), fines up to 18 million pounds or 10 percent of worldwide revenue, Australia comparison. Generic UK bedroom (3.6 x 4.4 x 2.6 m), generic smartphone 72 x 152 x 7.5 mm, generic banknote 156 x 66 mm.

## 1. Plan (drawn in numbers, metres)
Bedroom 3.6 x 4.4 m, bed 1.5 x 2.1 m, bedside table 0.45 x 0.4 m, desk 0.9 x 0.55 m, window 1.2 x 1.4 m. Regulator office 3.6 x 3.6 m, desk 1.8 x 0.8 m. Open-plan screens room: three desk rows 4.8 x 0.7 m, five 0.55 m monitors each. Committee room 7 x 8 m with four bench rows of nine seats. Podium 1.0 x 0.7 x 1.1 m. Map table 4.2 x 2.4 m. Phone wall 5 x 8 phones at 0.17 x 0.26 m pitch.

## 2. Elevation and massing
Bedroom: back wall with window left of the bed, string lights at 2.3 m, poster at 1.7 m. Regulator: shelves at 1.0 m and 1.6 m with sixteen box files each, framed blank certificate at 2.2 m. Committee room: four windows 1.1 x 1.9 m, five pendant lights at 2.8 m. Sign post 2.8 m with a 1.24 m diamond plate.

## 3. Materials and colour script
Night blue (phones, glow) against warm amber (lamps, window, banknotes). Dark oak with clear coat, fabric duvet (roughness 0.92, strong bump), anodised aluminium phone bodies, emissive screens, brass, felted paper, green leather, red desert dirt. Dominant: cool glow on dark; accent: the single warm practical in each frame.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es07/blender/stills/sets.py, parts.py), procedural PBR. No faces, no logos, no readable text; icons are shapes.
1. bed, mattress, duvet with folds
2. two pillows
3. headboard
4. bedside table and lamp (off)
5. glass of water
6. books on the bedside
7. desk with book stack
8. blank poster
9. string lights, 14 bulbs
10. plush toy shape
11. rug
12. window with night glow
13. wall calendar with 31 digits and a circled 16
14. cupcake with a candle
15. phone body, bezel, camera island
16. padlock icon
17. play icon
18. music-note icon
19. ghost icon
20. chat-bubble icon
21. face-outline frame and brackets
22. phone wall of 40
23. desk rows of 15 list screens
24. stamped folder, ink pad, stamp, pens
25. magnifier, tray with papers, mug, banker's lamp
26. exercise book with lines, pencil, ruler, school bag, globe
27. over-ear headphones with ring glow
28. ID-style blank card with scan line
29. 40 banknote stacks of 40 notes, tied stack
30. podium, nameplate disc, microphone, water glass
31. committee benches, chairs and pendants
32. kangaroo road sign, outback scrub, white lines
33. map landmasses and graticule
34. ajar door with hall light wedge
35. slippers
36. phone on a pillow in the morning

## 5. Lighting plan
Night rooms: cool window area (160 W) plus the phone's own emissive point (24 W), haze 0.01. Icon phones: a cool key at 90 to 100 W in the icon's colour and a warm-neutral kick. Regulator: a warm banker's spot (70 W) with a cool window fill. School: bright window area (600 W), warm. Podium: two warm spots (900 W) at 45 degrees. Sign: a red-orange low sun area (8000 W). Door: a warm hall area (500 W) into a dark room.

## 6. Camera plan
01: 34 mm f/2.2 from the foot of the bed, focus on the phone. 01a: 60 mm f/2, focus on the circled 16, the cupcake blurred in front. 02, 03a, 03b, 03c, 05a, 06a: 70 mm f/1.8 close on a phone. 03: 34 mm f/2.8 from the right, side move across the wall. 04: 32 mm from a high corner. 04a: 34 mm f/2.2. 05: 36 mm f/2.2. 06: 40 mm f/2 over the card. 07, 07a: 45 and 70 mm low. 08: 36 mm f/2.2. 09: 26 mm f/3.2 down the room. 10: 42 mm f/3.5 low from the road. 10a: 48 mm f/2.8 over the map. 11: 30 mm f/2.2. 12: 45 mm f/2.

## 7. Animation beats
Slow pushes (5 to 14 percent) on close props, a sideways track along the phone wall (03) and screens (04), a drift across the map (10a). The play, music, ghost and chat phones push in on the icon. The scan line on 06 and 06a is a held frame; screens stay lit.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (phone 72 x 152 mm, note 156 x 66 mm, doors and rooms in metres).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled in the hero shots (foreground prop, midground subject, background glow or wall).
- [x] No faces, no children, no logos, no readable text (icons and digits only).
- [x] Previewed in Cycles tiny renders; Eevee final is rendered on the owner's laptop.
