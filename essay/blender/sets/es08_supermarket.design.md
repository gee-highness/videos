# Design brief: es08 supermarket, rewards card, records, operations room and the street (all 21 pictures)
Story job: Show a supermarket group switching off online shopping and rewards after two cyber incidents, with no people, logos or readable text: a dark checkout, a failed basket on a phone, a chained trolley bay (shut), a loyalty card and fourteen million index cards (the data), a blank form with birthdates, a letterbox (addresses), a padlocked bank card (what wasn't taken), an operations room and a server rack with one red light (the second incident), shop fronts, toys and a delivery bag (the businesses hit), a podium (the apology), government buildings and a satellite dish (the agencies), an unknown caller, a hooded silhouette (the claimed hacker), a message at the door (scams) and a basket on a kitchen table (the question).
Discipline: Production designer with a retail architect and a prop designer.
Real-world basis: Facts from projects/es08/research.md: breach of the Everyday Rewards database (about 14 million records; names, birthdates, addresses, emails, phones, card numbers), shutdown of online shopping and rewards across Woolworths Supermarkets (Australia and NZ), BIG W and Milkrun, stores open, agencies involved, a hacker's unverified claim. Generic supermarket aisle (3 m high, shelves 1.9 m, aisle 3 m), generic bank card 85.6 x 54 mm, generic 19-inch server rack 0.6 x 0.9 x 2.0 m.

## 1. Plan (drawn in numbers, metres)
Supermarket 10 x 14 m, gondola shelves 1.5 x 0.45 x 1.9 m in three bays each side, checkout 0.8 x 1.8 m. Trolley bay shelter 3.0 x 4.2 x 2.3 m with 11 trolleys (0.54 x 0.95 m). Index-card field 34 rows x 19 columns (0.1 x 0.2 m cards). Ops room 9 x 9 m, three desk rows 6 m wide. Server room: six racks 0.6 m wide, 18 units each. Shop fronts 7 x 2.9 m. Toy aisle 8 x 12 m. Dish 4.4 m wide on a 3.6 m pedestal. Government buildings 14 x 14 x 16 m and 11 x 14 x 16 m.

## 2. Elevation and massing
Supermarket: ceiling light strips every 2.4 m at 2.95 m, shelves with five rows of packs. Street: lamp posts at 5 to 7 m, awnings at 2.9 m, a sign band at 3.5 m. Government: eight columns per facade, five window storeys. Dish: rim ring, three feed arms to a feed horn at 6.2 m.

## 3. Materials and colour script
Cool fluorescent white and tile for the supermarket, dusk orange for the street scenes, night blue for the phone and data scenes, cold cyan-green for the hacker, red for each alarm (basket error, server LED, hood glow of nothing). Glossy tile with clear coat, brushed steel, painted brick, felted paper, coated cards, brass, rubber wheels, anodised phone bodies. Dominant cool; accent one red per frame.

## 4. Set dressing (the lived-in layer)
Built in code (projects/es08/blender/stills/sets.py, parts.py), procedural PBR; no logos, text, faces or people.
1. gondola shelves with rows of generic packs
2. blank price rails
3. ceiling light strips
4. glossy tile floor
5. checkout belt
6. dark till screen
7. card reader
8. basket on the belt
9. dark lane light
10. phone with a basket icon
11. red error circle
12. 11 steel trolleys with wheels
13. shelter roof and posts
14. chain and padlock
15. car-park lamp posts
16. painted lines
17. loyalty card with barcode stripes
18. coins
19. 646 index cards in rows, with red tabs
20. paper form with blank fields and checkboxes
21. pen and lamp
22. wall calendar with a circled date
23. letterbox on a garden wall
24. house with warm windows
25. bank card and brass padlock
26. operations room: wall of screens, desks, monitors and chairs
27. server racks with 108 LEDs and one red
28. shop fronts with awnings and blank sign bands
29. toy aisle with balloons
30. delivery tote with straps on a doorstep
31. podium, microphone, nameplate
32. government facades with columns and windows
33. satellite dish with feed arms and red beacon
34. phone with a ringing avatar
35. silhouette at a laptop
36. front door with porch light and a message on a phone
37. basket with groceries on a kitchen table

## 5. Lighting plan
Supermarket: ceiling strips (140 W each) with cool haze. Trolley bay and street: a low warm sodium area (700 to 2200 W) with a cool fill. Data scenes: one cool spot (220 W) from above and a warm kick. Ops room: cool wall glow (200 W) and red banner. Server room: red point (50 W) from the failing unit. Podium: two warm spots (900 W). Dish: a warm low spot (9000 W) and a red beacon point. Hacker: only the laptop's green glow (14 W).

## 6. Camera plan
01: 28 mm f/3, low from the foot of the aisle. 01a, 10, 11: 65 to 70 mm f/1.8 on a phone. 02: 36 mm f/2.8 from the car park. 03, 05: 60 mm f/2. 03a: 32 mm f/2.8 low in the card rows. 04: 50 mm. 04a: 60 mm. 04b: 50 mm f/2 over the wall. 06: 24 mm f/3.2 down the room. 06a: 40 mm f/2.2. 07: 32 mm sideways. 07a: 26 mm. 07b: 50 mm. 08: 36 mm. 09: 28 mm f/4. 09a: 30 mm f/3.5. 10a: 32 mm f/2.2. 12: 36 mm f/2.2.

## 7. Animation beats
Pushes of 6 to 14 percent, a track along the shop fronts (07), a long push into the card field (03a, 25 percent) so the number feels endless, a rise on the dish (09a), a slow track past the server racks (06a). Screens stay lit; the red LED is a held frame.

## 8. Review checklist (tick each before final render)
- [x] Scale and proportions match real dimensions (card 85.6 x 54 mm, rack 0.6 x 0.9 x 2.0 m, shelves 1.9 m).
- [x] Every surface has a procedural PBR material, no flat colours.
- [x] Three depth layers are filled in the hero shots.
- [x] No faces, no children, no logos, no readable text (digits on the calendar only).
- [x] Previewed in Cycles tiny renders; Eevee final is rendered on the owner's laptop.
