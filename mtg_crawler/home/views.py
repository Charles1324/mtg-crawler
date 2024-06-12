import datetime
import json
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator
from django.db.models import Min
import requests
from .models import *

from home.find_all_unique_card import FindAllUniqueCard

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
    


def home(request):
    # Limite de pagination par page
    # page_size = 24
    # page_number = request.GET.get("page", 1)

    # # Annoter et grouper par card_fk pour obtenir des cartes uniques
    # unique_cards_db = (Cards.objects
    #                    .select_related('card_fk', 'card_condition_fk', 'card_vendor_fk')
    #                    .values('card_fk')
    #                    .annotate(min_id=Min('card_id'))
    #                    .order_by('card_fk'))

    # # Extraire les IDs uniques
    # unique_card_ids = [item['min_id'] for item in unique_cards_db]

    # # Paginer les IDs uniques
    # paginator = Paginator(unique_card_ids, page_size)
    # page_obj = paginator.get_page(page_number)

    # # Récupérer les cartes uniques pour la page courante
    # cards_db = Cards.objects.filter(card_id__in=page_obj.object_list).select_related('card_fk', 'card_condition_fk', 'card_vendor_fk')

    # # Dictionnaire pour stocker les cartes uniques avec leurs vendeurs et leur disponibilité
    # unique_cards = {}

    # # Parcours des cartes pour les regrouper par leur identifiant unique
    # for card_db in cards_db:
    #     card_key = card_db.card_fk

    #     # Si la carte n'existe pas encore dans le dictionnaire, l'ajouter
    #     if card_key not in unique_cards:
    #         unique_cards[card_key] = {
    #             "card_id": card_db.card_id,
    #             "card_info_name": card_db.card_fk.card_info_name,
    #             "card_condition": card_db.card_condition_fk.condition,
    #             "card_price": card_db.card_price,
    #             "card_vendor_link": card_db.card_vendor_link,
    #             "card_image": card_db.card_fk.card_info_image,
    #             "vendors": [],
    #             "is_available": card_db.card_available  # Ajout du champ de disponibilité
    #         }

    #     # Vérifier la disponibilité et ajouter le vendeur
    #     card_availability = Cards.objects.filter(card_fk=card_db.card_fk, card_available=True).first()
    #     if card_availability:
    #         unique_cards[card_key]["is_available"] = True

    #     unique_cards[card_key]["vendors"].append({
    #         "vendor_name": card_db.card_vendor_fk.vendor_name,
    #         "card_available": card_db.card_available
    #     })

        

    # # Convertir le dictionnaire en une liste de cartes uniques
    # all_cards = list(unique_cards.values())

    all_cards, page_obj = FindAllUniqueCard.find(request.GET.get("page"))

    page_obj.number
    page_obj.paginator.num_pages

    # more_next_paginator = True
    # more_prev_paginator = True
    # num_page = 0
    # page_num = page_obj.number
    # next_page = []
    # prev_page = []

    # while(more_next_paginator):
    #     if page_num >= page_obj.paginator.num_pages - 1:
    #         more_next_paginator = False
    #     else:
    #         next_page.append({"link" : "?page=" + str(page_num + 1), "num" : page_num + 1})
    #         page_num+=1
    #         num_page+=1

    #     if num_page == 3:
    #         more_next_paginator = False

    # page_num = page_obj.number
    # num_page = 0

    # while(more_prev_paginator):
    #     if page_num <= 2:
    #         more_prev_paginator = False
    #         prev_page.reverse()
    #     else:
    #         prev_page.append({"link" : "?page=" + str(page_num - 1), "num" : page_num - 1})
    #         page_num-=1
    #         num_page+=1
            
    #     if num_page == 3:
    #         more_prev_paginator = False
    #         prev_page.reverse()

    next_page, prev_page = FindAllUniqueCard.paginator_management(page_obj)

    data = {
        "page_obj": page_obj,
        "all_cards": all_cards,
        "next_page": next_page,
        "prev_page": prev_page
    } 
    return render(request, "home/index.html", data)

def search(request):
    if request.method == "POST":
        card_name = request.POST["search_card"]
    else:
        card_name = ""
    return redirect("search", card_name)

def search_card(request, card_name):

    cards = CardsInfos.objects.filter(card_info_name__icontains=card_name)

    all_cards, page_obj = FindAllUniqueCard.find(request.GET.get("page", 1), cards)

    next_page, prev_page = FindAllUniqueCard.paginator_management(page_obj)


    data = {
        "page_obj": page_obj,
        "all_cards": all_cards,
        "next_page": next_page,
        "prev_page": prev_page
    } 

    return render(request, "home/index.html", data)
 
def card_detail(request, card_id):
    card = Cards.objects.get(card_id=card_id)
    all_same_cards = Cards.objects.filter(card_fk=card.card_fk)
    is_available = False

    price_to_show = 0
    condition_to_show = ""
    set_to_show = card.card_fk.card_info_set_fk.set_full_name
    rarity_to_show = card.card_fk.card_info_rarity_fk.rarity
    vendors = {}


    for info in all_same_cards:
        if info.card_available and not is_available:
            is_available = True
            price_to_show = info.card_price
            condition_to_show = info.card_condition_fk.condition

        if info.card_vendor_fk.vendor_name not in vendors:
            vendors[info.card_vendor_fk.vendor_name] = []

        vendors[info.card_vendor_fk.vendor_name].append({"condition" : info.card_condition_fk.condition, "price" : info.card_price, "is_available" : info.card_available, "vendor_link" : info.card_vendor_link})


    vendor_table = []
    for vendor, condition in vendors.items():
        vendor_to_add = {}
        for cond in condition:
            if cond["is_available"]:
                vendor_to_add = {"vendor" : vendor, "is_available" : cond["is_available"], "condition" : cond["condition"], "price" : cond["price"], "vendor_link" : cond["vendor_link"]}
                break
            elif vendor_to_add == {}:
                vendor_to_add = {"vendor" : vendor, "is_available" : cond["is_available"], "condition" : cond["condition"], "price" : cond["price"], "vendor_link" : cond["vendor_link"]}

        vendor_table.append(vendor_to_add)


    if price_to_show == 0 and condition_to_show == "":
        price_to_show = card.card_price
        condition_to_show = card.card_condition_fk.condition

    data = {
        "card" : card,
        "all_vendor" : all_same_cards,
        "is_available" : is_available,
        "vendor_table" : vendor_table,
        "price_to_show" : price_to_show,
        "condition_to_show" : condition_to_show,
        "set_to_show" : set_to_show.title(),
        "rarity_to_show" : rarity_to_show,
    }
    return render(request, "home/card_detail.html", data)


def contact(request):
    
    if request.method == "POST":
        contactEmail = request.POST["email"]
        contactSubject = request.POST["subjet"]
        contactMessage = request.POST["message"]

        subject = f"!!! CONTACT !!! - {contactSubject}"
        message = f"Envoyer par : {contactEmail}\nSujet : {contactSubject}\nMessage : {contactMessage}"

        from_email = settings.EMAIL_HOST_USER
        to_list = [settings.EMAIL_HOST_USER]
        send_mail(subject, message, from_email, to_list, fail_silently=False)

        subject = f"Auto reply - {contactSubject}"
        message = "Votre message a bien été envoyer.\nNous vous répondrons aux courant des prochains jours ouvrables.\n\nMerci de votre patience.\n\nMTG Crawler"
        from_email = settings.EMAIL_HOST_USER
        to_list = [contactEmail]
        send_mail(subject, message, from_email, to_list, fail_silently=False)

        messages.success(request, "Votre message a été envoyer avec succès!")

    return render(request, "home/contact.html")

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
        datas = response.json()
    
        # Traiter les données récupérées
        for element in datas["data"]:
            if not CardsSets.objects.filter(set_abbreviation=element["code"].lower(), set_full_name=element["name"].lower()):
                print(element["name"].lower())
                cards_sets = CardsSets(
                    set_full_name = element["name"].lower(),
                    set_abbreviation = element["code"].lower()
                )
                cards_sets.save()
    



    return render(request, "home/index.html")