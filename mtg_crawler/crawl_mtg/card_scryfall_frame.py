import requests

from crawl_mtg.items import CardsColorsItem, CardsSetsItem, CardsRarityItem



def determine_color(colors):
    all_colors = CardsColorsItem.django_model.objects.all()
    number_colors = len(colors)

    if number_colors == 0:
        return CardsColorsItem.django_model.objects.get(color_id=6)


    for color in all_colors:
        if colors == color.color_abbreviation.split(","):
            return color

    return CardsColorsItem.django_model.objects.get(color_id=6)

def determine_set(set_abv=None, set_name=None):
    all_sets = CardsSetsItem.django_model.objects.all()

    for card_set in all_sets:
        if card_set.set_abbreviation.lower() == set_abv.lower() and card_set.set_full_name.lower() == set_name.lower():
            return card_set

    return None

def determine_rarity(rarity_card):
    all_rarity = CardsRarityItem.django_model.objects.all()

    for c_rarity in all_rarity:
        if c_rarity.rarity.lower() == rarity_card.lower():
            return c_rarity

    return None

def modal_dfc_card(card):
    card_faces = {
        "image" : "",
        "text" : "",
        "power" : None,
        "toughness" : None,
        "artist" : "",
    }

    try:
        card_faces["image"] = card[0].get("image_uris").get("border_crop") + "," + card[1].get("image_uris", "None").get("border_crop")
    except AttributeError:
        card_faces["image"] = None
    card_faces["text"] = card[0].get("oracle_text") + " // " + card[1].get("oracle_text")
    card_faces["power"] = str(card[0].get("power")) + " // " + str(card[1].get("power"))
    card_faces["toughness"] = str(card[0].get("toughness")) + " // " + str(card[1].get("toughness"))
    card_faces["artist"] = card[0].get("artist")

    return card_faces

def get_card_info(card, card_layout, info_to_get):
    if card_layout == "modal_dfc":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            try:
                card_face_1 = str(card_faces[0].get("image_uris").get("border_crop"))
                card_face_2 = str(card_faces[1].get("image_uris", "None").get("border_crop"))
                return card_face_1 + "," + card_face_2
            except AttributeError:
                return None
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "double_faced_token":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            try:
                card_face_1 = str(card_faces[0].get("image_uris").get("border_crop"))
                card_face_2 = str(card_faces[1].get("image_uris", "None").get("border_crop"))
                return card_face_1 + "," + card_face_2
            except AttributeError:
                return None
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "reversible_card":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            try:
                card_face_1 = str(card_faces[0].get("image_uris").get("border_crop"))
                card_face_2 = str(card_faces[1].get("image_uris", "None").get("border_crop"))
                return card_face_1 + "," + card_face_2
            except AttributeError:
                return None
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "split":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            return card.get("image_uris", {}).get("border_crop")
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "flip":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            return card.get("image_uris", {}).get("border_crop")
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "transform":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            try:
                return str(card_faces[0].get("image_uris").get("border_crop")) + "," + str(card_faces[1].get("image_uris", "None").get("border_crop"))
            except AttributeError:
                return None
        elif info_to_get == "artist":
            return card_faces[0].get("artist")
        else:
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))

    elif card_layout == "adventure":
        card_faces = card["card_faces"]
        if info_to_get == "image":
            return card.get("image_uris", {}).get("border_crop")
        elif info_to_get == "oracle_text":
            return str(card_faces[0].get(info_to_get)) + " // " + str(card_faces[1].get(info_to_get))
        else:
            return card.get(info_to_get)

    else:
        if info_to_get == "image":
            return card.get("image_uris", {}).get("border_crop")
        else:
            return card.get(info_to_get)

def create_card_model(card_info, card_layout):
    return {
        "scryfall_id" : card_info["id"],
        "card_info_name" : card_info['name'],
        "card_info_image" : get_card_info(card_info, card_layout, "image"),
        "card_info_cost" : get_card_info(card_info, card_layout, "cmc"),
        "card_info_text" : get_card_info(card_info, card_layout, "oracle_text"),
        "card_info_power" : get_card_info(card_info, card_layout, "power"),
        "card_info_toughness" : get_card_info(card_info, card_layout, "toughness"),
        "card_info_type" : get_card_info(card_info, card_layout, "type_line"),
        "card_info_set_fk" : determine_set(card_info.get('set'), card_info.get('set_name')),
        "card_info_artist" : get_card_info(card_info, card_layout, "artist"),
        "card_info_collectors_number" : card_info["collector_number"],
        "card_info_color_fk" : determine_color(card_info.get('color_identity')),
        "card_info_rarity_fk" : determine_rarity(card_info.get('rarity')),
    }

def error(card, ex):
    print(f"This card is a problem :: {card}")
    print(f"Exeption is :: {ex}")