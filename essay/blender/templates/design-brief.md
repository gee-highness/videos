# Design brief: <set name>   (complete EVERY section; `render.py` refuses a set whose brief still has "TODO")
Story job: TODO (what this place must make the viewer feel/understand, tied to the line being spoken)
Discipline: TODO (architect = exterior | interior designer = room | city planner = street/city | vehicle designer = car/plane/boat | landscape architect = garden/park | prop designer = hero object)
Real-world basis: TODO (the real place, era, region, climate; sources and the facts used. Invented places: the real reference they borrow from)

## 1. Plan (drawn in numbers, metres)
TODO site/floor plan: footprint, plot size, setbacks, room sizes, road width, lane/sidewalk widths, orientation to the sun. Use essay/blender/dims.py values.

## 2. Elevation and massing
TODO storeys, floor-to-floor height, roof type and pitch, porch/stoop, window and door schedule (count, size, sill height), chimney, materials per surface.

## 3. Materials and colour script
TODO material schedule (surface: source texture id, scale, wear), palette of 5 colours max with a dominant, an accent and a warm/cool contrast; shape language (round = friendly, sharp = tense).

## 4. Set dressing (the lived-in layer)
TODO at least 25 named props for a hero shot, in 3 depth layers (foreground / midground / background), each placed for a reason that tells the story. Source for each (Poly Haven id, built, or sourced).

## 5. Lighting plan
TODO time of day and sky (HDRI id), key / fill / rim with colour temperature, every practical light (lamp, window, headlights) and what it lights, fog/haze, shadows direction.

## 6. Camera plan
TODO lens (mm), f-stop, focus subject, the move (dolly/crane/orbit, start and end positions), framing rule (thirds, leading lines, foreground frame), cut points tied to the words ([cue]).

## 7. Animation beats
TODO what moves, when, with what easing (frames), and the story reason.

## 8. Review checklist (tick each before final render)
- [ ] Scale and proportions match real dimensions (dims.py), nothing floats, nothing intersects.
- [ ] Every surface has a real texture (no flat colour) and believable wear.
- [ ] Three depth layers are filled; at least 25 props in a hero shot.
- [ ] Practical lights light what they should; exposure reads on a phone screen.
- [ ] Palette is on the colour script; the silhouette reads at thumbnail size.
- [ ] The picture matches the words spoken at the moment it is on screen.
