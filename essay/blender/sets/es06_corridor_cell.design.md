# Design brief: es06 corridor and cell (shots 01, 01a)
Story job: Make the viewer feel an ordinary secure corridor with one door standing open and daylight beyond it: 'something impossible is about to happen' (line: 'A convicted murderer just walked out of prison'). 01a: the closed cell door says 'murderer' with no person shown.
Discipline: Architect (interior) with a prison planner's eye.
Real-world basis: Generic modern European prison. Facts used from projects/es06/research.md: the prison opened in 2022, is Belgium's largest, 19 buildings, over 1,000 inmates (F10); the car was found about 90 min later in Couvin, about 115 km south (F7). No claim is made that any picture shows the real building: dimensions are standard design values, not measurements of it.

## 1. Plan (drawn in numbers, metres)
Corridor 2.4 m wide x 2.7 m high x 32 m long, along +Y. Cell doors every 4 m on both sides (y = 4, 8 ... 28). The open door is on the left at y = 8, swung 95 degrees into a 3.2 x 3.4 m cell whose far wall has a 0.9 x 0.7 m window. Double door with a small warm window at the far end. Camera stands at y = 0.4 to 0.6, x = 0.45, 1.5 m high.

## 2. Elevation and massing
Door leaf 0.91 x 2.04 m in a dark steel frame (0.08 x 0.14 m), slit window 0.4 x 0.15 m at 1.55 m, food hatch 0.34 x 0.12 m at 0.95 m, lever handle and lock plate at 1.0 m, three hinges. Walls: lower band to 1.1 m in teal-grey, upper pale green-grey, block lines at 1.1 and 1.9 m, 0.12 m dark skirting, yellow guide line 0.1 m wide. Ceiling: concrete with a 0.3 m cable tray, vent grilles, three dome cameras, strip lights every 3 m.

## 3. Materials and colour script
Polished sealed concrete floor (roughness 0.2, clear coat 0.35); painted block walls (roughness 0.72, bump 0.25); concrete ceiling; dark steel frames; powder-coated slate-blue doors (coat 0.2). Palette: dominant slate blue-grey, accent warm amber (slit light, window), contrast cool strip light against warm daylight in the open cell. Shape language: repeated rectangles, hard and institutional.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es06/blender/stills/sets.py and parts.py), generic and procedural; no free CC0 assets were available when these sets were written, so every material is a procedural PBR (roughness variation, bump, wear). Swap in Poly Haven textures later with essay/blender/assets.py if wanted.
1. 14 cell doors with blank number plates
2. open cell door and cell (bunk with mattress, small table, window)
3. dome cameras x3
4. strip lights x10
5. cable tray
6. vent grilles x3
7. bench (steel, 1.4 m)
8. fire extinguisher and red bracket
9. mop bucket and mop
10. key cabinet
11. blank notice board with strips
12. green exit sign (blank)
13. yellow guide line
14. floor scuffs x10
15. door hinges x3 per door
16. lock plates and lever handles
17. food hatches
18. skirting
19. block lines
20. double end door and its warm window
21. ceiling vents
22. door frames x15
23. wall band paint line
24. hatch handles
25. slit window frames

## 5. Lighting plan
Cool fluorescent strips (about 4500 K feel, area lights 100 to 150 W) as the key; a strong warm daylight area light inside the open cell (4,500 W, 1.6 m) pouring through the doorway; thin cool haze (density 0.004). Slit windows and the end window glow warm. Exposure keeps the open doorway the brightest point.

## 6. Camera plan
01: 24 mm, f/3.2, camera 1.5 m high at x = 0.45, aimed at (-0.7, 8, 1.1), focus on the open door; push 10 percent. 01a: 42 mm, f/2.8, 1.5 m high, frontal on a closed door, push 8 percent; cuts on the word 'murderer'.

## 7. Animation beats
01: slow push toward the open door (10 percent of focus distance, eased). 01a: slow push to the slit window. No other motion; the stillness is the tension.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (scenes built from the numbers above; checked in preview renders).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled (foreground, midground, background) in the hero shots.
- [ ] Practical lights light what they should; exposure reads on a phone screen (previewed in Cycles here; confirm in Eevee on the laptop).
- [x] Palette is on the colour script; silhouettes read at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen (check with `node essay/essay.cjs check es06` after the render).
- [x] No faces, no readable text, no logos, no real person; the child is never shown.
