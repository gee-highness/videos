"""Every es08 picture and its scene. Keys are the engine's picture names (NN for the shot, NNa, NNb for its cues in spoken order)."""
import sets as S

SHOTS = {
    "01": S.supermarket, "01a": S.basket_error_phone, "02": S.trolley_bay,
    "03": S.loyalty_card, "03a": S.index_card_field,
    "04": S.paper_form, "04a": S.calendar_date, "04b": S.letterbox,
    "05": S.card_padlock,
    "06": S.ops_room, "06a": S.server_red,
    "07": S.shop_fronts, "07a": S.toy_aisle, "07b": S.delivery_bag,
    "08": S.podium, "09": S.gov_buildings, "09a": S.satellite_dish,
    "10": S.unknown_caller, "10a": S.hacker_silhouette,
    "11": S.message_door, "12": S.shopping_basket,
}

def reset(): pass
