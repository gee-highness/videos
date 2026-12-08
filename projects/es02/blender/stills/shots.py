"""Every es02 picture id and the scene that builds it. Shared by stills.py and animate.py."""
import indoor as I, outdoor as O

SHOTS = {
    "01": O.house_wide, "01b": O.house_window, "02": O.house_mid, "02b": O.house_push,
    "03": O.house_door, "03b": I.deed_1958, "03c": I.cheque_1958, "04": O.vault,
    "05": I.breakfast_bag, "05b": I.breakfast_sandwich, "06": O.street_side, "06b": O.street_tower,
    "07": I.flip_phone, "07b": I.calendar_2020, "07c": I.phone_choice,
    "08": I.boy_desk, "08b": I.certificate,
    "09": O.coins_low, "09b": O.coins_track, "09c": O.coins_compare,
    "10": O.tower_far, "10b": O.tower_up, "11": I.calendar_2006, "11b": I.wax_letter,
    "12": O.coin_jars, "12b": O.lantern_one, "12c": O.lanterns_many, "12d": O.family_table,
    "13": I.final_letter, "14": O.house_night, "14b": O.house_door_night,
}


def engine_name(shot):
    """Shot-list ids count the first picture as the shot itself (03, 03b, 03c); the engine wants 03, 03a, 03b."""
    return shot[:2] + ("abcdefgh"[ord(shot[2]) - ord("b")] if len(shot) > 2 else "")


def reset():
    O._LEAF.clear()
