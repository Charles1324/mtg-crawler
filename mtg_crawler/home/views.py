import datetime
import json
from django.shortcuts import render
from django.db import transaction
import requests
from .models import *

#url_bulk = "https://api.scryfall.com/bulk-data"


def determine_color(colors):
    all_colors = CardsColors.objects.all()
    number_colors = len(colors)

    if number_colors == 0:
        return 6

    
    for color in all_colors:
        if colors == color.color_abbreviation.split(","):
            return color.color_id

    return 6

def determine_set(set_abv=None, set_name=None):
    all_sets = CardsSets.objects.all()
    
    for card_set in all_sets:
        if card_set.set_abbreviation.lower() == set_abv.lower() and card_set.set_full_name.lower() == set_name.lower():
            return card_set.set_id
        
    return None

def determine_rarity(rarity_card):
    all_rarity = CardsRarity.objects.all()

    for c_rarity in all_rarity:
        if c_rarity.rarity.lower() == rarity_card.lower():
            return c_rarity.rarity_id
        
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
    return CardsInfos(
        scryfall_id = card_info["id"],
        card_info_name = card_info['name'],
        card_info_image = get_card_info(card_info, card_layout, "image"),
        card_info_cost = get_card_info(card_info, card_layout, "cmc"),
        card_info_text = get_card_info(card_info, card_layout, "oracle_text"),
        card_info_power = get_card_info(card_info, card_layout, "power"),
        card_info_toughness = get_card_info(card_info, card_layout, "toughness"),
        card_info_type = get_card_info(card_info, card_layout, "type_line"),
        card_info_set_fk = determine_set(card_info.get('set'), card_info.get('set_name')),
        card_info_artist = get_card_info(card_info, card_layout, "artist"),
        card_info_collectors_number = card_info["collector_number"],
        card_info_color_fk = determine_color(card_info.get('color_identity')),
        card_info_rarity_fk = determine_rarity(card_info.get('rarity')),
    )

def error(card, ex):
    print(f"This card is a problem :: {card}")
    print(f"Exeption is :: {ex}")
    

# Create your views here.
def home(request):
    return render(request, "home/index.html")


def import_cards_info(request):
    # url = "https://api.scryfall.com/cards"

    with open("../../default-cards.json", 'r', encoding='utf-8') as f:
        all_cards = json.load(f)

    card_to_add = []
    count = 0

    number_assert_total = int(len(all_cards) / 2000)
    number_assert = 0

    for card in all_cards:
        sf_id = card["id"]
        card_name = card['name']
        collect_number = card.get('collector_number', '000')
        layout_models = card['layout']

        if not CardsInfos.objects.filter(card_info_name=card_name, scryfall_id=sf_id, card_info_collectors_number=collect_number).exists() and layout_models != "art_series" and layout_models != "vanguard":
            card_to_add.append(create_card_model(card, layout_models))

            count+=1

        if count == 2000:
            with transaction.atomic():
                CardsInfos.objects.bulk_create(card_to_add)

            card_to_add = []
            count = 0
            number_assert+=1
            print(f"Range have been add in the Bd :: ({number_assert}/{number_assert_total})")

    if len(card_to_add) > 0:
        with transaction.atomic():
            CardsInfos.objects.bulk_create(card_to_add)

        print(f"Range have been add in the Bd (FINISH FUCK YEAH!!!!) :: ({number_assert}/{number_assert_total})")

    return render(request, "home/index.html")


def import_new_cards_info(request):
    with open("../../default-cards.json", 'r', encoding='utf-8') as f:
        all_cards = json.load(f)

    card_to_add = []
    count = 0

    number_assert_total = int(len(all_cards) / 2000)
    number_assert = 0

    today = datetime.datetime.now()
    ym = f"{today.year}-06"
    print(ym)

    for card in all_cards:
        sf_id = card["id"]
        card_name = card['name']
        collect_number = card.get('collector_number', '000')
        layout_models = card['layout']

        if ym in card["released_at"] and layout_models != "art_series" and layout_models != "vanguard":
            print("Ici")
            card_to_add.append(create_card_model(card, layout_models))

            count+=1

        if count == 2000:
            with transaction.atomic():
                CardsInfos.objects.bulk_create(card_to_add)

            card_to_add = []
            count = 0
            number_assert+=1
            print(f"Range have been add in the Bd :: ({number_assert}/{number_assert_total})")

    if len(card_to_add) > 0:
        with transaction.atomic():
            CardsInfos.objects.bulk_create(card_to_add)

        print(f"Range have been add in the Bd (FINISH FUCK YEAH!!!!) :: ({number_assert}/{number_assert_total})")

    return render(request, "home/index.html")


def import_sets(request):
    response = requests.get("https://api.scryfall.com/sets/")

    if response.status_code == 200:
        data = response.json()
    
        # Traiter les données récupérées
        for element in data["data"]:
            if not CardsSets.objects.filter(set_abbreviation=element["code"].lower(), set_full_name=element["name"].lower()):
                print(element["name"].lower())
                cards_sets = CardsSets(
                    set_full_name = element["name"].lower(),
                    set_abbreviation = element["code"].lower()
                )
                cards_sets.save()
    



    return render(request, "home/index.html")