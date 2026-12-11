"""Every es07 picture and its scene. Keys are the engine's picture names: a shot with [cue] pictures has NN and NNa, NNb... in spoken order."""
import sets as S

SHOTS = {
    "01": S.bedroom, "01a": S.birthday_calendar, "02": S.locked_phone,
    "03": S.phone_wall, "03a": S.play_phone, "03b": S.music_phone, "03c": S.ghost_phone, "03d": S.phone_wall,
    "04": S.screens_desk, "04a": S.regulator_desk,
    "05": S.school_desk, "05a": S.chat_phone, "05b": S.headphones, "05c": S.school_desk,
    "06": S.scan_card, "06a": S.face_outline_phone,
    "07": S.banknotes_lamp, "07a": S.banknote_band,
    "08": S.podium, "09": S.committee_room,
    "10": S.road_sign, "10a": S.world_map,
    "11": S.door_ajar, "12": S.pillow_phone,
}

def reset(): pass
