from django.shortcuts import get_object_or_404

import os
import django
import sys
sys.path.append("C:/Users/charl/OneDrive/Bureau/mtg-crawler/mtg_crawler")
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

from crawl_mtg.items import CardsConditionsItem, LanguageItem

def card_condition(card_title):
    is_foil = False
    condition = card_title.replace("-", " ").strip()
    card_language_fk = ""

    if "Foil" in card_title:
        is_foil = True
        if "/ Foil" in card_title:
            condition = condition.replace("/ Foil", "").strip()
        else:
            condition = condition.replace("Foil", "").strip()

    if "French" in card_title:
        card_language_fk = get_object_or_404(LanguageItem.django_model, language_abbreviation="FR")
        condition = condition.replace("French", "").strip()
    else:
        card_language_fk = get_object_or_404(LanguageItem.django_model, language_abbreviation="EN")
        
    if "/ Regular" in condition:
        condition = condition.replace("/ Regular", "").strip()
    
    all_condition = [
        "Near Mint",
        "Lightly Played",
        "Moderately Played",
        "Heavily Played",
        "Damaged",
    ]

    match condition:
        case "Mint / Near Mint":
            condition = all_condition[0]
        case "NM":
            condition = all_condition[0]
        case "Slightly Played":
            condition = all_condition[1]
        case "SP":
            condition = all_condition[1]
        case "Light Play":
            condition = all_condition[1]
        case "Moderate Play":
            condition = all_condition[2]
        case "MP":
            condition = all_condition[2]
        case "Heavy Play":
            condition = all_condition[3]
        case "Damage":
            condition = all_condition[4]
        case _:
            condition = all_condition[0]


    card_condition_fk = get_object_or_404(CardsConditionsItem.django_model, condition=condition)

    return is_foil, card_condition_fk, card_language_fk



condition_test = "Near Mint Foil French"

if __name__ == "__main__":
    test = card_condition(condition_test)