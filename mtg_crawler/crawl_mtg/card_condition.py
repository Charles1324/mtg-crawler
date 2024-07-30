from django.shortcuts import get_object_or_404

from pathlib import Path
import environ

# Pour importer les variables d'environnement.
import dotenv
dotenv.load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env()
environ.Env.read_env(env_file=str(BASE_DIR / "crawl_mtg" / ".env"))

import os
import sys
import django

# Django Integration
sys.path.append(env("PATH"))
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

from crawl_mtg.items import CardsConditionsItem, LanguageItem

def card_condition(card_title):
    is_foil = "Foil" in card_title
    condition = card_title.replace("-", " ").strip()

    if is_foil:
        if "/ Foil" in card_title:
            condition = card_title.replace("/ Foil", "").strip()
        else:
            condition = card_title.replace("Foil", "").strip()

    # Language handling
    language_map = {
        "French": "FR",
        "": "EN"
    }
    language_key = "French" if "French" in card_title else ""
    card_language_fk = get_object_or_404(LanguageItem.django_model, language_abbreviation=language_map[language_key])
    condition = condition.replace("French", "").strip()

    # Conditions handling
    condition_map = {
        "Mint / Near Mint": "Near Mint",
        "Near Mint": "Near Mint",
        "NM": "Near Mint",
        "Slightly Played": "Lightly Played",
        "Lightly Played": "Lightly Played",
        "Light Play": "Lightly Played",
        "SP": "Lightly Played",
        "Moderate Play": "Moderately Played",
        "Moderately Played": "Moderately Played",
        "MP": "Moderately Played",
        "Heavy Play": "Heavily Played",
        "Heavily Played": "Heavily Played",
        "Damage": "Damaged",
        "Damaged": "Damaged"
    }
    condition = condition_map.get(condition, "Near Mint")

    card_condition_fk = get_object_or_404(CardsConditionsItem.django_model, condition=condition)

    return is_foil, card_condition_fk, card_language_fk



condition_test = "Near Mint Foil French"

if __name__ == "__main__":
    test = card_condition(condition_test)