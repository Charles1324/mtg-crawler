from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.admin.views.decorators import staff_member_required, user_passes_test
from django.core.paginator import Paginator

from .models import *


def is_superuser(user):
    return user.is_superuser
superuser_required = user_passes_test(is_superuser, login_url='/admin/home_page', redirect_field_name=None)

def pagination_model(model, request):
    page_size = 18

    paginator = Paginator(model, page_size)
    page = request.GET.get("page")

    try:
        return paginator.page(page)
    except:
        return paginator.page(1)


def custom_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_home_page')

    error_message = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_home_page')
        elif user is not None and user.is_staff is not True:
            error_message = "Accès non-autorisé"
        else:
            error_message = "Nom d'utilisateur ou mot de passe invalide"
            
    return render(request, 'registration/login.html', {'error_message': error_message})

def custom_logout(request):
    logout(request)
    return redirect('admin_login')


@staff_member_required
def home(request):
    return render(request, "admin/index.html")


@staff_member_required
def cards_view(request):
    cards = Cards.objects.all().order_by("card_fk__card_info_name")

    cards_pag = pagination_model(cards, request)

    data = {
        "cards" : cards_pag,
    }

    return render(request, "admin/cards.html", data)


@staff_member_required
def cards_infos_view(request):
    cards_infos = CardsInfos.objects.all().order_by("card_info_name")

    cards_infos_pag = pagination_model(cards_infos, request)

    data = {
        "cards_infos" : cards_infos_pag,
    }
    
    return render(request, "admin/cards_infos.html", data)


@staff_member_required
def sets_view(request):
    sets = CardsSets.objects.all().order_by("set_full_name")

    sets_pag = pagination_model(sets, request)

    data = {
        "sets" : sets_pag,
    }
    
    return render(request, "admin/sets.html", data)


@staff_member_required
def vendors_view(request):
    vendors = Vendors.objects.all().order_by("vendor_name")

    vendors_pag = pagination_model(vendors, request)

    data = {
        "vendors" : vendors_pag,
    }
    
    return render(request, "admin/vendors.html", data)


@staff_member_required
def users_view(request):
    users = AuthUser.objects.all()

    users_pag = pagination_model(users, request)

    data = {
        "users" : users_pag,
    }
    
    return render(request, "admin/users.html", data)