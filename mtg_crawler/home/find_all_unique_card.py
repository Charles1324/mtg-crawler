from django.core.paginator import Paginator
from django.db.models import Min
from .models import *



class FindAllUniqueCard():
    
    def find(page_num, cards_name=None):
        # Limite de pagination par page
        page_size = 24
        page_number=page_num

        # Construire la requête de base
        base_query = Cards.objects.select_related('card_fk').values('card_fk', 'card_foil').annotate(min_id=Min('card_id')).order_by('card_fk', 'card_foil')
        
        # Ajouter un filtre si 'cards_name' est fourni
        if cards_name is not None:
            base_query = base_query.filter(card_fk__in=cards_name)
        

        # Extraire les IDs uniques
        unique_card_ids = [item['min_id'] for item in base_query]

        paginator = Paginator(unique_card_ids, page_size)
        page_obj = paginator.get_page(page_number)

        # Récupérer les cartes uniques pour la page courante
        cards_db = Cards.objects.filter(card_id__in=page_obj.object_list).select_related('card_fk')

        unique_cards = {}

        def check_is_available(card, is_foil):
            card_available = Cards.objects.filter(card_fk=card.card_fk, card_available=True, card_foil=is_foil).first()

            if card_available:
                return True
            else:
                return False
            
        def price_average(card, is_foil):
            cards = Cards.objects.filter(card_fk=card.card_fk, card_foil=is_foil).order_by("card_price")

            lower_price = 0
            first_price = 0

            for card in cards:
                if first_price == 0:
                    first_price = card.card_price
                if card.card_available:
                    lower_price = card.card_price
                    break
            
            if lower_price == 0:
                lower_price = first_price
            
            return lower_price
        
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
        
        def get_image(is_dual_face, image):
            if is_dual_face:
                return image.split(",")
            else:
                return image

        # Parcours des cartes pour les regrouper par leur identifiant unique
        for card_db in cards_db:
            card_key = (card_db.card_fk, card_db.card_foil)

            # Si la carte n'existe pas encore dans le dictionnaire, l'ajouter
            if card_key not in unique_cards:
                dual_face = "," in card_db.card_fk.card_info_image
                
                unique_cards[card_key] = {
                    "card_id": card_db.card_id,
                    "card_info_name": card_db.card_fk.card_info_name,
                    "card_price": price_average(card_db, card_db.card_foil),
                    "dual_face": "," in card_db.card_fk.card_info_image,
                    "card_image": get_image(dual_face, card_db.card_fk.card_info_image),
                    "is_foil": card_db.card_foil,
                    "add_in_title": add_in_title(card_db),
                    "is_available": check_is_available(card_db, card_db.card_foil)  # Ajout du champ de disponibilité
                }

        # Convertir le dictionnaire en une liste de cartes uniques
        all_cards = list(unique_cards.values())

        return all_cards, page_obj
    

    def paginator_management(page_obj, request=None):
        more_next_paginator = True
        more_prev_paginator = True
        num_page = 0
        page_num = page_obj.number
        next_page = []
        prev_page = []

        next = "?page=" + str(page_num + 1)
        prev = "?page=" + str(page_num - 1)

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

        return next_page, next, prev_page, prev