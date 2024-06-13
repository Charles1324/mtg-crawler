from django.core.paginator import Paginator
from django.db.models import Min
from .models import *

class FindAllUniqueCard():

    def find(page_num, cards_name=None):
        # Limite de pagination par page
        page_size = 24
        page_number=page_num

        if cards_name == None:
            unique_cards_db = (Cards.objects
                            .select_related('card_fk', 'card_condition_fk', 'card_vendor_fk')
                            .values('card_fk')
                            .annotate(min_id=Min('card_id'))
                            .order_by('card_fk'))
        else:
            unique_cards_db = (Cards.objects
                            .select_related('card_fk', 'card_condition_fk', 'card_vendor_fk')
                            .values('card_fk')
                            .annotate(min_id=Min('card_id'))
                            .order_by('card_fk')
                            .filter(card_fk__in=cards_name))
        

        # Extraire les IDs uniques
        unique_card_ids = [item['min_id'] for item in unique_cards_db]

        # Paginer les IDs uniques
        paginator = Paginator(unique_card_ids, page_size)
        page_obj = paginator.get_page(page_number)

        # Récupérer les cartes uniques pour la page courante
        cards_db = Cards.objects.filter(card_id__in=page_obj.object_list).select_related('card_fk', 'card_condition_fk', 'card_vendor_fk')


        # Dictionnaire pour stocker les cartes uniques avec leurs vendeurs et leur disponibilité
        unique_cards = {}

        # Parcours des cartes pour les regrouper par leur identifiant unique
        for card_db in cards_db:
            card_key = card_db.card_fk

            # Si la carte n'existe pas encore dans le dictionnaire, l'ajouter
            if card_key not in unique_cards:
                unique_cards[card_key] = {
                    "card_id": card_db.card_id,
                    "card_info_name": card_db.card_fk.card_info_name,
                    "card_condition": card_db.card_condition_fk.condition,
                    "card_price": card_db.card_price,
                    "card_vendor_link": card_db.card_vendor_link,
                    "card_image": card_db.card_fk.card_info_image,
                    "vendors": [],
                    "is_available": card_db.card_available  # Ajout du champ de disponibilité
                }

            # Vérifier la disponibilité et ajouter le vendeur
            card_availability = Cards.objects.filter(card_fk=card_db.card_fk, card_available=True).first()
            if card_availability:
                unique_cards[card_key]["is_available"] = True

            unique_cards[card_key]["vendors"].append({
                "vendor_name": card_db.card_vendor_fk.vendor_name,
                "card_available": card_db.card_available
            })

        # Convertir le dictionnaire en une liste de cartes uniques
        all_cards = list(unique_cards.values())

        return all_cards, page_obj
    

    def paginator_management(page_obj):
        more_next_paginator = True
        more_prev_paginator = True
        num_page = 0
        page_num = page_obj.number
        next_page = []
        prev_page = []

        while(more_next_paginator):
            if page_num >= page_obj.paginator.num_pages - 1:
                more_next_paginator = False
            else:
                next_page.append({"link" : "?page=" + str(page_num + 1), "num" : page_num + 1})
                page_num+=1
                num_page+=1

            if num_page == 2:
                more_next_paginator = False

        page_num = page_obj.number
        num_page = 0

        while(more_prev_paginator):
            if page_num <= 2:
                more_prev_paginator = False
                prev_page.reverse()
            else:
                prev_page.append({"link" : "?page=" + str(page_num - 1), "num" : page_num - 1})
                page_num-=1
                num_page+=1
                
            if num_page == 2:
                more_prev_paginator = False
                prev_page.reverse()

        return next_page, prev_page