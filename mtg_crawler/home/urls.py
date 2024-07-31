from django.urls import path

from . import views

urlpatterns = [
    # For import sets
    #path("", views.import_sets, name='import_sets'),
    # path("", views.import_cards_info, name='import_sets'),
    #path("", views.import_new_cards_info, name='import_sets'),
    path("", views.home, name='home_page'),
    path("search/", views.search, name='search'),
    path("suggest-cards/", views.suggest_cards, name='suggest_cards'),
    path("search/<str:card_info_id>", views.search_card_by_id, name='search_card_by_id'),
    path("search/name/<str:card_info_name>", views.search_card_by_name, name='search_card_by_name'),
    path("carddetail/<str:card_id>", views.card_detail, name='card_detail_page'),
    path("carddetail/createalert/<str:card_id>", views.create_card_alert, name='create_card_alert'),
    path("update/", views.update, name='update_page'),
    path("contact/", views.contact, name='contact_page'),
    path("politique/", views.politique, name='politique_page'),
    path("resetpassword/", views.reset_password, name='reset_password_page'),
    path("newpassword/<str:uidb64>/<str:token>", views.new_password, name='new_password_page'),
    path("confirmation/", views.confirmation, name='confirmation_send_page'),

    path('profil/', views.profil, name="profil"),
    path('profil/changestatealert/<str:alert_id>', views.enable_disable_card_alert, name="changestatealert"),
    path('profil/deletealert/<str:alert_id>', views.delete_card_alert, name="deletealert"),
    path("signin/", views.signin, name="signin_page"),
    path("signout/", views.custom_logout, name="signout"),
    path("signup/", views.signup, name="signup_page"),
    path('activate/<str:uidb64>/<str:token>', views.activate, name='activate'),
    path('changepassword/', views.change_password, name='change_password_page'),
    path('editprofil/', views.edit_profil, name="edit_profil"),
    path('deleteaccount/', views.delete_account, name="delete_account"),
]