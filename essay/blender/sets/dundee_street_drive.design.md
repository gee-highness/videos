# Design brief: dundee_street_drive (shots 06, 06b)
Story job: even in his eighties he drove himself to work: the plain sedan, the short ride, the modest tower ahead.
Discipline: vehicle designer + city planner
Real-world basis: his reported daily driver is a 2014 Cadillac XTS (earlier a 2006 DTS). XTS approx length 5.15, width 1.86 (without mirrors), height 1.50, wheelbase 2.84, track 1.60 (confirm against the manufacturer spec). Route: Dundee residential streets east on Farnam toward 3555 Farnam (the office tower, about 2 km). Dawn.
## 1. Plan (metres)
Street 7.0 wide (two 3.5 lanes) plus 2.4 parking lane, curb 0.15, sidewalk 2.0, boulevard strip 1.5 with trees every 12 m. Houses 7.5 setback, lots 20 wide. Car pulls out of a drive at x=0 and travels 30 m along the curb lane. Tower 1.8 km away: render as a 64 m silhouette in haze, 28 percent of frame height at 85 mm.
## 2. Elevation and massing
Car: low sedan silhouette, long hood, three-box shape, A-pillar 62 degrees, window line 1.05, tumblehome, a chrome waist line, tail lamps as a vertical light bar. Houses: 2-storey brick and stucco masses with porches, pitched roofs.
## 3. Materials and colour script
Car paint: dark metallic grey #3E4249 (clearcoat, flake, subtle orange-peel bump), glass tinted, chrome #BFC4CC, tyres rubber with sidewall texture, alloy wheels. Street asphalt_04, curbs concrete_pavement, lawn grass_ground. Palette: dawn peach #F4B88A sky horizon, blue shadows, grey car as the calm centre.
## 4. Set dressing (28 props)
Car with mirrors, wipers, door handles, number plates (blank plates), brake lights, reflections; parked cars x3 (covered_car, silhouettes), street trees x6 (leafy built), street_lamp_01 x2 (still lit), fire_hydrant, mailboxes x4, trash bins on the curb x3 (metal_trash_can), newspaper on lawns x3, kids' bike on a lawn, basketball hoop on a drive, sprinkler (garden_sprinkler_01), power pole (modular_electricity_poles), road centre dashes, a manhole cover (water_manhole_cover), fallen leaves, breath of mist at ground level, a distant bus stop, lit kitchen windows x3.
## 5. Lighting plan
HDRI dawn (aarfontein_dawn): sun 3 degrees above the horizon behind the tower, warm rim on the car roofline 3000K; sky fill 8000K; headlights 4000K low beam cones; street lamps 2800K fading; ground mist density 0.015 below 1.2 m.
## 6. Camera plan
06: 50 mm f/2.2 side track at 0.8 m height, moving with the car, start (-3, -6, 0.8) end (4, -6, 0.9), focus on the front wheel arch then the door. 06b: 85 mm f/2.8 locked off at car height looking down the street toward the tower, car recedes.
## 7. Animation beats
Car rolls from the drive: suspension dips 0.02 on the kerb, accelerates with easing over 40 frames; wheels rotate to match speed; brake lamps blink once at the stop line.
## 8. Review checklist
- [ ] Scale matches dims.py; nothing floats or intersects
- [ ] Every surface textured with believable wear
- [ ] Three depth layers filled, 25+ props in hero shots
- [ ] Practicals light what they should; reads on a phone
- [ ] Palette on the es02 colour script; silhouette reads small
- [ ] Picture matches the words at its cue time
