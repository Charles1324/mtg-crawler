import json
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.contrib import messages
from django.db import transaction
from django.contrib.auth import authenticate, login, logout
import requests
from .models import *

from home.find_all_unique_card import FindAllUniqueCard
from home.determine_function import *

#url_bulk = "https://api.scryfall.com/bulk-data"

def clear_session(request):
    request.session.clear()
    return redirect("home_page")


def home(request):
    data = {
        "home_page" : True
    }

    return render(request, "home/index.html", data)


def search(request):
    if request.method == "POST":
        card_name = request.POST["search_card"]
        if card_name == "":
            card_name = "empty name"
    else:
        card_name = "empty name"

    try:
        return redirect("search", card_name)
    except:
        return redirect("home_page")


def search_card(request, card_name):
    no_card_found = False

    cards = CardsInfos.objects.filter(card_info_name__icontains=card_name)

    all_cards, page_obj = FindAllUniqueCard.find(request.GET.get("page", 1), cards)

    next_page, next, prev_page, prev = FindAllUniqueCard.paginator_management(page_obj)

    if all_cards == []:
        no_card_found = True


    data = {
        "page_obj": page_obj,
        "all_cards": all_cards,
        "next_page": next_page,
        "next": next,
        "prev_page": prev_page,
        "prev": prev,
        "no_card_found": no_card_found
    }

    return render(request, "home/index.html", data)

def card_detail(request, card_id):
    card = Cards.objects.get(card_id=card_id)
    all_same_cards = Cards.objects.filter(card_fk=card.card_fk, card_foil=card.card_foil).order_by("card_price")
    is_available = False

    price_to_show = 0
    first_price = 0
    condition_to_show = ""
    first_condition = ""
    set_to_show = card.card_fk.card_info_set_fk.set_full_name
    rarity_to_show = card.card_fk.card_info_rarity_fk.rarity
    vendors = {}
    is_foil = card.card_foil

    for info in all_same_cards:
        if first_price == 0 and first_condition == "":
            first_price = info.card_price
            first_condition = info.card_condition_fk.condition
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
        price_to_show = first_price
        condition_to_show = first_condition

    def add_in_title(card):
        if card.card_textured:
            return "(Textured Foil)"
        elif card.card_serialized:
            return "(Serialized)"
        elif card.card_promo:
            return "(Promo Pack)"
        elif card.card_prerelease_promo:
            return "(Prerelease Promo)" 
        elif card.card_foil:
            return "(Foil)"
        
        return False

    data = {
        "card" : card,
        "all_vendor" : all_same_cards,
        "is_available" : is_available,
        "vendor_table" : vendor_table,
        "price_to_show" : price_to_show,
        "condition_to_show" : condition_to_show,
        "set_to_show" : set_to_show.title(),
        "rarity_to_show" : rarity_to_show,
        "is_foil" : is_foil,
        "add_in_title" : add_in_title(card),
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

        return redirect("home_page")

    return render(request, "home/contact.html")


def update(request):
    return render(request, "home/update.html")


def signin(request):
    error_message = None

    if request.method == 'POST':
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('profil')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'registration/signup.html', {'error_message': error_message})

def custom_logout(request):
    logout(request)
    return redirect('boutique-index')


# -----------------------------------------------------------------------------
# For creat db Cards_infos and cards_sets
# -----------------------------------------------------------------------------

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
    set_abrv = "acr" # Changer l'abrv du set ici
    response = requests.get(f"https://api.scryfall.com/cards/search?q=set:{set_abrv}")

    all_cards = response.json()

    card_to_add = []
    count = 0

    number_assert_total = int(len(all_cards) / 2000)
    number_assert = 0

    for card in all_cards["data"]:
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


def import_sets(request):
    response = requests.get("https://api.scryfall.com/sets/")

    if response.status_code == 200:
        datas = response.json()

        # Traiter les données récupérées
        for element in datas["data"]:
            if not CardsSets.objects.filter(set_abbreviation=element["code"].lower(), set_full_name=element["name"].lower()):
                cards_sets = CardsSets(
                    set_full_name = element["name"].lower(),
                    set_abbreviation = element["code"].lower()
                )
                cards_sets.save()

    return render(request, "home/index.html")