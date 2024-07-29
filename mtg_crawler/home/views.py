import re
import meilisearch
import datetime
import json
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.db import transaction

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str

from django.views.decorators.http import require_GET
from django.http import JsonResponse

import requests
from .models import *
from .tokens import generate_token

from home.find_all_unique_card import FindAllUniqueCard
from home.determine_function import *
from home.notifications import notifications

#url_bulk = "https://api.scryfall.com/bulk-data"

def home(request):
    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

    client = meilisearch.Client('http://127.0.0.1:7700')
    index = client.get_index('CardsInfos')
    index.delete_all_documents()
    
    cards = CardsInfos.objects.all()
    print("-"*50)
    qty_add = 0
    documents = []
    for card in cards:
        documents.append({
            "card_info_id": card.card_info_id,
            "id" : card.card_info_id,
            "scryfall_id": card.scryfall_id,
            "card_info_name": card.card_info_name,
            "card_info_image": card.card_info_image,
            "card_info_cost": card.card_info_cost,
            "card_info_power": card.card_info_power,
            "card_info_toughness": card.card_info_toughness,
            "card_info_type": card.card_info_type,
            "card_info_color_fk": card.card_info_color_fk.color_id,
            "card_info_rarity_fk": card.card_info_rarity_fk.rarity_id,
            "card_info_set_fk": card.card_info_set_fk.set_id,
        })

        if len(documents) == 1000:
            try:
                client = meilisearch.Client('http://127.0.0.1:7700')
                index = client.get_index('CardsInfos')
                index.add_documents(documents)
                qty_add += len(documents)
                print("-"*50)
                print(f"BULK ADD - {qty_add}")
                print("-"*50)
                documents = []
            except: 
                print("*"*50)
                print(f"ERROR!!!!!!!!!!!!!!")
                print("*"*50)

    client = meilisearch.Client('http://127.0.0.1:7700')
    index = client.get_index('CardsInfos')
    index.add_documents(documents)
    qty_add += len(documents)
    print("-"*50)
    print(f"BULK ADD - {qty_add} - END")
    print("-"*50)

    data = {
        "home_page" : True,
        "notification" : notification
    }

    return render(request, "home/index.html", data)


def escape_special_characters(text):
    # Échapper les caractères spéciaux pour la recherche
    return re.sub(r'([\\^$.*+?()[\]{}|/])', r'\\\1', text)

def search_cards(request, card_name):
    no_card_found = False

    ## READ
    print("-"*50)
    
    # client = meilisearch.Client('http://127.0.0.1:7700')
    # index = client.get_index('CardsInfos')
    # index.delete_all_documents()

    cards = CardsInfos.meilisearch.search(card_name)
    print(cards)
    print("-"*50)

    # cards = []
    all_cards, page_obj = FindAllUniqueCard.find(request.GET.get("page", 1), cards)

    ## ADD
    if all_cards == []:
        forest = CardsInfos.objects.filter(card_info_name__icontains=card_name)
        print("-"*50)
        documents = []
        for card in forest:
            documents.append({
                "card_info_id": card.card_info_id,
                "id" : card.card_info_id,
                "scryfall_id": card.scryfall_id,
                "card_info_name": card.card_info_name,
                "card_info_image": card.card_info_image,
                "card_info_cost": card.card_info_cost,
                "card_info_power": card.card_info_power,
                "card_info_toughness": card.card_info_toughness,
                "card_info_type": card.card_info_type,
                "card_info_color_fk": card.card_info_color_fk.color_id,
                "card_info_rarity_fk": card.card_info_rarity_fk.rarity_id,
                "card_info_set_fk": card.card_info_set_fk.set_id,
            })
        
        client = meilisearch.Client('http://127.0.0.1:7700')
        index = client.get_index('CardsInfos')
        index.add_documents(documents)
        print("Carte ajouter")
        print("-"*50)

    next_page, next, prev_page, prev = FindAllUniqueCard.paginator_management(page_obj)

    if all_cards == []:
        no_card_found = True

    return all_cards, page_obj, next_page, next, prev_page, prev, no_card_found

def search(request):
    card_name = escape_special_characters(request.POST.get("search_card", ""))

    all_cards, page_obj, next_page, next, prev_page, prev, no_card_found = search_cards(request, card_name)

    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

    data = {
        "page_obj": page_obj,
        "all_cards": all_cards,
        "next_page": next_page,
        "next": next,
        "prev_page": prev_page,
        "prev": prev,
        "no_card_found": no_card_found,
        "notification" : notification
    }

    return render(request, "home/index.html", data)


@require_GET
def suggest_cards(request):
    query = request.GET.get('q', '')
    if query:
        results = CardsInfos.meilisearch.search(query)
        suggestions = [{"id": hit.card_info_id, "name": hit.card_info_name, "image": hit.card_info_image} for hit in results[:5]]
        return JsonResponse(suggestions, safe=False)
    return JsonResponse([], safe=False)


def search_card(request, card_info_id):
    card_info = CardsInfos.objects.get(card_info_id=card_info_id)
    card_name = escape_special_characters(card_info.card_info_name)

    all_cards, page_obj, next_page, next, prev_page, prev, no_card_found = search_cards(request, card_name)

    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

    data = {
        "page_obj": page_obj,
        "all_cards": all_cards,
        "next_page": next_page,
        "next": next,
        "prev_page": prev_page,
        "prev": prev,
        "no_card_found": no_card_found,
        "notification" : notification
    }

    return render(request, "home/index.html", data)

def card_detail(request, card_id):
    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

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
        "notification" : notification
    }
    return render(request, "home/card_detail.html", data)


def contact(request):
    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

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
    
    data = {
        "notification" : notification
    }

    return render(request, "home/contact.html", data)


def update(request):
    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

    data = {
        "notification" : notification
    }

    return render(request, "home/update.html", data)


def reset_password(request):
    if request.method == "POST":
        email = request.POST["email"].strip()
        if User.objects.filter(email=email).exists():
    
            myuser = User.objects.get(email=email)

            if myuser.is_active != 0:
                from_email = settings.EMAIL_HOST_USER
                to_list = [myuser.email]

                current_site = get_current_site(request)
                email_subject = "Password reset - MTG Crawler"
                message2 = render_to_string("email_reset_password.html", {
                    "domain" : current_site.domain,
                    "uid" : urlsafe_base64_encode(force_bytes(myuser.pk)),
                    "token" : generate_token.make_token(myuser)
                })
                send_mail(email_subject, message2, from_email, to_list, fail_silently=True)

            return redirect("confirmation_send_page")
        else:
            return redirect("confirmation_send_page")

    return render(request, "registration/reset_password.html")


def confirmation(request):
    return render(request, "registration/confirmation.html")


def new_password(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        myuser = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
        myuser = None

    if myuser is None:
        return render(request, "activation_failed.html")

    if request.method == "POST":
        pass1 = request.POST["password"].strip()
        pass2 = request.POST["password2"].strip()

        if pass1 != pass2:
            messages.error(request, "The password entered does not match!")
            return redirect('new_password_page', uidb64, token)
        elif len(pass1) < 10:
            messages.error(request, "The password entered is too short!")
            return redirect('new_password_page', uidb64, token)
        
        if myuser is not None and generate_token.check_token(myuser, token):
            myuser.set_password(pass1)
            myuser.save()
            messages.success(request, "Password was reset successfully!")
            return redirect("signin_page")
        else:
            messages.error(request, "An error has occurred for more information or for assistance please contact us via the contact form.")
            return redirect("signin_page")
    else:
        username = myuser.username
        return render(request, "registration/new_password.html", {"username" : username})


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

    return render(request, 'registration/signin.html', {'error_message': error_message})


def signup(request):
    if request.method == "POST":
        username = request.POST["username"].strip()
        email = request.POST["email"].strip()
        pass1 = request.POST["pass1"].strip()
        pass2 = request.POST["pass2"].strip()
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "The email entered is already in use!")
            return redirect('signup_page')
        elif email == "":
            messages.error(request, "Please enter your email!")
            return redirect('signup_page')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "The username entered is already in use!")
            return redirect('signup_page')
        elif username == "":
            messages.error(request, "Please enter your username!")
            return redirect('signup_page')
                            
        if pass1 != pass2:
            messages.error(request, "The password entered does not match!")
            return redirect('signup_page')
        elif len(pass1) < 10:
            messages.error(request, "The password entered is too short!")
            return redirect('signup_page')
        
    
        myuser = User.objects.create_user(username, email, pass1)
        myuser.is_active = False
        myuser.save()

        token = generate_token.make_token(myuser)

        current_site = get_current_site(request)
        email_subject = "Welcome on MTG Crawler - Confirming your email"
        message = render_to_string("email_confirmation.html", {
            "name" : myuser.username,
            "domain" : current_site.domain,
            "uid" : urlsafe_base64_encode(force_bytes(myuser.pk)),
            "token" : token
        })
        from_email = settings.EMAIL_HOST_USER
        to_list = [myuser.email]

        send_mail(email_subject, message, from_email, to_list, fail_silently=True)
        messages.success(request, "Your account has been successfully created.\nPlease check your email to confirm activation.")
        return redirect("signin_page")
    
    return render(request, "registration/signup.html")


def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        myuser = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
        myuser = None
    
    if myuser is not None and generate_token.check_token(myuser, token):
        myuser.is_active = True
        myuser.save()

        messages.success(request, "Your account has been successfully activated!")
        return redirect("signin_page")
    elif myuser.is_active == 1:
        messages.success(request, "Your account has been successfully activated!")
        return redirect("signin_page")
    else:
        return render(request, "activation_failed.html")


def custom_logout(request):
    logout(request)
    return redirect('home_page')


def politique(request):
    notification = None
    if request.user.is_authenticated:
        notification = notifications(request.user.id)

    data = {
        "notification" : notification
    }

    return render(request, "home/politique.html", data)


@login_required
def profil(request):
    user_id = request.user.id
    user_cards_alerts = CardsAlerts.objects.filter(user_fk=user_id)
    decks = DecksUser.objects.filter(user_fk=user_id)
    cards_alerts = []

    notification = notifications(request.user.id)

    for alert in user_cards_alerts:
        card_info = Cards.objects.filter(card_id=alert.card_fk.card_id).first()
        if card_info:
            if alert.is_active:
                alert_status = "Enable"
            else:
                alert_status = "Disable"
            cards_alerts.append({"alert_id" : alert.id, "card_name" : card_info.card_fk.card_info_name, "card_id" : card_info.card_id, "alert_creation_date" : alert.creation_date, "alert_status" : alert_status, "is_active" : alert.is_active})

    data = {
        "cards_alerts" : cards_alerts,
        "notification" : notification,
        "decks" : decks,
    }
    return render(request, "home/profil.html", data)


@login_required
def enable_disable_card_alert(request, alert_id):
    alert = CardsAlerts.objects.get(id=alert_id)

    if alert.is_active:
        alert.is_active = 0
    else:
        alert.is_active = 1

    alert.save()

    return redirect('profil')


@login_required
def delete_card_alert(request, alert_id):
    alert = CardsAlerts.objects.get(id=alert_id)
    alert.delete()
    
    return redirect('profil')


@login_required
def change_password(request):
    user = request.user
    username = user.username

    if request.method == "POST":
        ancienPw = request.POST["password1"].strip()
        nouveauPw1 = request.POST["password2"].strip()
        nouveauPw2 = request.POST["password3"].strip()

        user = authenticate(request, username=username, password=ancienPw)

        if user is not None:
            if nouveauPw1 != nouveauPw2:
                messages.error(request, "The new password does not match!")
                return redirect("change_password_page")
            elif len(nouveauPw1) < 10:
                messages.error(request, "The password entered is too short!")
                return redirect('change_password_page')
            
            request.user.set_password(nouveauPw1)
            request.user.save()

            messages.success(request, "The password was successfully changed.")
            return redirect("signin_page")
        else:
            messages.error(request, "The old password entered is invalid!")
            return redirect("change_password_page")
    
    return render(request, "registration/changepassword.html", {"username" : username})


@login_required
def create_card_alert(request, card_id):
    user_id = request.user.id
    user = AuthUser.objects.get(id=user_id)
    card = Cards.objects.get(card_id=card_id)
    card_info = card.card_fk
    date = datetime.datetime.now()
    formatted_date = date.strftime("%Y-%m-%d %H:%M:%S")

    if CardsAlerts.objects.filter(user_fk=user, card_fk=card):
        print(CardsAlerts.objects.filter(user_fk=user, card_fk=card))
        messages.error(request, "You already have an alert for this card.")
        return redirect('card_detail_page', card_id)
    else:
        CardsAlerts.objects.create(user_fk=user, card_fk=card, card_info_fk=card_info, creation_date=formatted_date, is_active=True, is_foil=card.card_foil)

        messages.success(request, "The alert was created successfully. You will be notified by email when this card is available from one of the sellers.")
        return redirect('card_detail_page', card_id)
    
@login_required
def delete_account(request):
    try:
        user_id = request.user.id
        user = AuthUser.objects.get(id=user_id)

        user.email = "Deleted@deleted.com"
        user.username = "Deleted"
        request.user.set_password("123_e32no#ndla&*@)(!nfkl__ie93mn.;èç43dsng.'=-+213$$@!!%?&[43¤}`~°)")
        user.save()

        messages.success(request, "Your account has been successfully deleted.")
        return redirect("signin_page")
    except:
        messages.error(request, "An error occurred while deleting your account, please check again or contact us for further assistance.")
        return redirect("profil")


@login_required
def edit_profil(request):
    if request.method == "POST":
        username = request.POST["username"].strip()
        email = request.POST["email"].strip()

        user_id = request.user.id
        user = AuthUser.objects.get(id=user_id)

        have_change = False

        if user.email != email.strip():
            if User.objects.filter(email=email).exists():
                messages.error(request, "The email entered is already in use!")
                return redirect('edit_profil')
            elif email == "":
                messages.error(request, "Please enter your email!")
                return redirect('edit_profil')
            
            have_change = True
        
        if user.username != username:
            if User.objects.filter(username=username).exists():
                messages.error(request, "The username entered is already in use!")
                return redirect('edit_profil')
            elif username == "":
                messages.error(request, "Please enter your username!")
                return redirect('edit_profil')
            
            have_change = True

        if have_change:
            try:
                user.username = username
                user.email = email
                user.save()

                messages.success(request, "The changes were made successfully!")
                return redirect('profil')
            except:
                messages.error(request, "An error occurred while editing!")
                return redirect('profil')
        
    return render(request, "registration/edit_profil.html")
    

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