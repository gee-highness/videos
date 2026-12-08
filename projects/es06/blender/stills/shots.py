"""Every es06 picture and the scene that builds it. Keys are the engine's picture names (01, 01a, 01b ...): a shot with [cue] pictures
has NN for the shot and NNa, NNb for the cues in order. Shared by stills.py and animate.py (essay/blender/project.py)."""
import sets as S

SHOTS = {
    "01": S.corridor, "01a": S.cell_door, "01b": S.hooded_jacket_on_chair,
    "04": S.visiting_room, "04a": S.four_chairs, "04b": S.closed_door,
    "05": S.folded_piles, "05a": S.chair_with_sweatshirt,
    "02": S.empty_doorway,
    "06": S.security_desk, "06a": S.clock_1330, "06b": S.two_jackets, "06c": S.exit_door_opening,
    "14": S.jackets_evening,
    "03": S.court_bench, "03a": S.doctor_desk, "03b": S.calendar_crossed,
    "07": S.prison_gate, "07a": S.car_rear_silhouettes,
    "08": S.motorway, "08a": S.abandoned_car, "08b": S.road_map,
    "09": S.notice_board,
    "10": S.prison_aerial, "10a": S.control_room, "11": S.empty_guard_chair,
    "12": S.dawn_van, "12a": S.calendar_november,
    "13": S.case_file, "13a": S.folder_stack,
}
