from django.urls import path

from . import views

urlpatterns = [
    path("", views.custom_login, name='admin_login'),
    path("logout/", views.custom_login, name='admin_logout'),
    path("home/", views.home, name='admin_home_page'),

    # link menu
    path("cards/", views.cards_view, name='admin_cards'),
    path("cards_infos/", views.cards_infos_view, name='admin_cards_infos'),
    path("sets/", views.sets_view, name='admin_sets'),
    path("vendors/", views.vendors_view, name='admin_vendors'),
    path("users/", views.users_view, name='admin_users'),
]