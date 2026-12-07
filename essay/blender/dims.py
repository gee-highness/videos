"""Real-world dimensions in metres. Build to these; designers never eyeball scale."""
DOOR_H, DOOR_W, DOOR_W_DOUBLE = 2.04, 0.91, 1.8
WINDOW_SILL, WINDOW_H, WINDOW_W = 0.9, 1.3, 0.9          # a typical double-hung
CEILING, FLOOR_TO_FLOOR, STAIR_RISE, STAIR_RUN, STAIR_W = 2.7, 3.2, 0.18, 0.28, 0.9
COUNTER, TABLE, SEAT, DESK, SOFA_SEAT, BED_H, SHELF_D = 0.91, 0.75, 0.45, 0.74, 0.43, 0.55, 0.3
ROOF_PITCH_COMMON, ROOF_PITCH_STEEP = 6 / 12, 10 / 12        # rise over run
LANE, SIDEWALK, PARKING_LANE, CURB_H, STREET_LAMP_H, LAMP_SPACING = 3.5, 2.0, 2.4, 0.15, 5.0, 30.0
LOT_SUBURB_W, LOT_SUBURB_D, FRONT_SETBACK = 20.0, 35.0, 7.5
CAR = dict(length=4.9, width=1.85, height=1.45, wheelbase=2.9, wheel_d=0.68, ground_clearance=0.15)   # large sedan
PERSON_H, EYE_H = 1.75, 1.6
