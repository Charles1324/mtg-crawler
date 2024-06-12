from django.urls import path

from . import views

urlpatterns = [
    # For import sets
    #path("", views.import_sets, name='import_sets'),
    # path("", views.import_cards_info, name='import_sets'),
    #path("", views.import_new_cards_info, name='import_sets'),
    path("", views.home, name='home_page'),
    path("search/", views.search, name='search'),
    path("search/<str:card_name>", views.search_card, name='search'),
    path("carddetail/<str:card_id>", views.card_detail, name='card_detail_page'),
    path("contact/", views.contact, name='contact_page'),
]