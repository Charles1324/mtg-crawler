import json
from django.shortcuts import render
import requests
from .models import *

#url_bulk = "https://api.scryfall.com/bulk-data"

# Create your views here.
def home(request):
    # url = "https://api.scryfall.com/cards"
    # all_cards = []

    i = 0

    # while url:
    #     response = requests.get(url)
    #     data = response.json()
    #     print(data)
    #     all_cards.append(data['data'])
    #     url = data.get("next_page")
    #     print(i)
    #     i+=1

    #     if i == 10:
    #         url = False
    #         break
    
    # for card in all_cards:
    #     print(card)

    # if response.status_code == 200:
    #     print(response)

    def determine_color(colors):
        card_colors = []
        all_colors = CardsColors.objects.all()
        number_colors = len(colors)

        if number_colors == 0:
            colors_id = CardsColors.objects.filter(color_abbreviation="C")
            return colors_id
        
        for color in all_colors:
            card_colors.append(color["color_abbreviation"].split(","))
            print(card_colors)
            
        

            

        return colors_id

    def determine_set(set_abv, set_name):
        pass

    #f = open("all-cards.json", 'r', encoding='utf-8')
    f = open("unique-artwork.json", 'r', encoding='utf-8')
    all_cards = json.load(f)
    for card in all_cards:
        print(card['name'])
        #i+=1
        if not CardsInfos.objects.filter(card_info_name=card['name'], card_info_image=card['image_uris']['border_crop'], card_info_collectors_number=card['collector_number']):
            card_for_add = CardsInfos(
                card_info_name = card['name'],
                card_info_image = card['image_uris']['border_crop'],
                card_info_cost = card['cmc'],
                card_info_text = card['oracle_text'],
                card_info_power = card['power'],
                card_info_toughness = card['toughness'],
                card_info_type = card['type_line'],
                card_info_set_fk = determine_set(card['set'], card['set_name']),
                card_info_artist = card['artist'],
                card_info_collectors_number = card['collector_number'],
                card_info_color_fk = determine_color(card['color_identity']),
                card_info_rarity_fk = card['rarity'],
            )

        break


    return render(request, "home/index.html")

def import_sets(request):
    f = open('Sets.json')
    all_sets = json.load(f)
    
    for set in all_sets:

        if not CardsSets.objects.filter(set_abbreviation=set['code'], set_full_name=set['Name']):
            cards_sets = CardsSets(
                set_full_name = set['Name'],
                set_abbreviation = set['code']
            )
            cards_sets.save()


    f.close()
    return render(request, "home/index.html")