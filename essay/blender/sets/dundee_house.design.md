# Design brief: dundee_house (shots 01, 01b, 02, 02b, 03, 14, 14b)
Story job: a modest home that outlasts 60 billion; callback bookends the video (01 and 14 share framing).
Discipline: architect + landscape architect
Real-world basis: 5505 Farnam St, Dundee, Omaha; built 1921 (George H. Payne, architect Charles Steinbaugh), Dutch Colonial, stucco over brick, gambrel roof, corner lot at 55th and Farnam, about 6,570 sq ft, five bedrooms (Omaha Exploration, AP-based reports, 2026). Neighbourhood: Dundee-Happy Hollow Historic District (Colonial, Georgian, Tudor Revival homes). A depiction, not a survey: refine from reference photos before the final.
## 1. Plan (metres)
Corner lot 30 x 40. House footprint 17.0 wide (E-W) x 10.5 deep, front facing the street (south), set back 7.5 from the sidewalk. Concrete front walk 1.2 wide, 9 m long, centred on the door. Side drive to the east, 3.0 wide. Hedge along the street side 0.9 tall. Sidewalk 2.0, curb 0.15, street 7.0 (two 3.5 lanes), parking lane 2.4 on the house side. Sun/sky: HDRI dusk, sun below horizon in the south-west.
## 2. Elevation and massing
Two full storeys (3.2 + 3.0) plus gambrel attic: eaves 6.0, knee 8.0 (lower pitch about 62 deg, inset 1.25 each side), ridge 9.5 (upper pitch about 20 deg). Symmetrical five-bay front: central door 0.91 x 2.04 with fanlight under a pedimented portico 2.4 x 1.8 on two white columns, two 6/6 double-hung windows each side (0.9 x 1.5, sill 0.9 on ground, 0.9 above), five windows on the second floor, full-width shed dormer with three windows. Dark-green louvred shutters on every window. Brick chimney at the east gable end, 1.0 x 0.7, rising 1.3 above the ridge. Walls cream stucco; brick base course 0.6 high; white trim.
## 3. Materials and colour script
Stucco: Poly Haven white_stucco tinted #D9C8A5 (scale 1.5 m, bump). Brick: brick_4 (chimney, base, portico step). Roof: grey_roof_tiles dark charcoal #3A3D45. Trim: smooth white paint #E8E4DA with chipped-edge wear. Shutters #2F4A3A. Door: oak_wood_planks painted #5B1E1E (oxblood). Lawn: grass_ground. Walk and sidewalk: concrete_pavement. Street: asphalt_04 with a faded centre line. Accent: window glow #FFB45A. Palette: stucco, charcoal, oxblood, green, glow.
## 4. Set dressing (27 props, 3 layers)
Foreground: iron picket fence section, hedge, mailbox on post, fallen autumn leaves (12 scattered cards), Poly Haven fire_hydrant. Midground: portico columns, brass house numbers and door knocker, door mat, porch lantern (Lantern_01 or wooden_lantern_01), wicker_basket_01 and planter_box_01 with seasonal plants, painted_wooden_bench on the portico, newspaper on the step, shutters, downspouts, gutter, two upstairs curtains lit warm. Background: two fir_tree_01 and a mature deciduous tree (built, leafy cards), neighbour houses as simple massed silhouettes with 3-4 lit windows, street_lamp_01 x2 at 30 m spacing, power line with Poly Haven modular_electricity_poles, parked sedan silhouette, chimney smoke wisp.
## 5. Lighting plan
HDRI aarfontein_dusk (blue hour) strength 0.9 for ambient 9000K. Key: warm window glow 3200K from the lit ground-floor windows (area lights behind glass, 90 W-equivalent each, one window brighter). Rim: cool area light camera-left behind the house 7000K, energy 1200. Practicals: porch lantern 2700K (animated warm-up frames 10-30 in shot 01), two street lamps 2900K with haze. Haze density 0.010 over the whole yard. Shot 14 (night): HDRI strength 0.25, all house windows dark, only street lamps and a dim porch lantern that fades to black on "front door".
## 6. Camera plan
01: 28 mm f/2.8, start (2.4, -21.0, 1.6) look (0, 0, 2.2), end (0.9, -14.2, 1.5) look (0, 0, 2.0), 4.0 s dolly with 0.02 m handheld. 02: continue to (0.5, -11.0, 1.5), lens ramps 28 to 36 mm. 03: 65 mm f/2.0 on the door, start (1.2, -4.8, 1.3) end (0.4, -3.6, 1.4), rack focus from the fence (foreground) to the knocker. 14: identical framing to 01 start and a slow push to the door; last frame black. Foreground fence out of focus in every wide.
## 7. Animation beats (24 fps)
Porch lantern energy 0 to 150 over frames 10-30 with two flickers; one window brightness dips and recovers at frame 62 ("ninety-six" cue); leaves drift 0.2 m; chimney smoke rises slowly; in 14 the porch lantern fades out over 20 frames on the last word.
## 8. Review checklist
- [ ] Scale matches dims.py; nothing floats or intersects
- [ ] Every surface textured with believable wear
- [ ] Three depth layers filled, 25+ props in hero shots
- [ ] Practicals light what they should; reads on a phone
- [ ] Palette on the es02 colour script; silhouette reads small
- [ ] Picture matches the words at its cue time
