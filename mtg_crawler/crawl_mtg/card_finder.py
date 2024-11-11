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


# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL
# CONNECTION A LA BD AVEC SQL

import re

from crawl_mtg.items import CardsInfosItem


def extract_card_name_and_set(card):
    card_title = card["title"]
    card_serialized = "Serialized" in card_title or "Serial Number" in card_title
    card_promo = "(Promo Pack)" in card_title
    card_prerelease_promo = "Prerelease Promos" in card_title

    # Extract collector number
    try:
        collector_number = card["variants"][0]["sku"].split("-")[1].split('//')[0]
        if not collector_number.isdigit():
            raise ValueError
    except:
        try:
            collector_number = card["variants"][0]["sku"].split("-")[2].split('//')[0].strip()
        except:
            collector_number = "999999999999"

    # Modify collector number based on card attributes
    if card_serialized:
        collector_number += 'z'
    elif card_promo:
        collector_number += 'p'
    elif card_prerelease_promo:
        collector_number += 's'
    elif "Topper" in card_title:
        collector_number = f"U{collector_number}"

    # Extract card set full name
    card_set_match = re.search(r"\[(.*?)\]", card_title)
    card_set_full_name = card_set_match.group(1) if card_set_match else ""

    # Extract card name
    card_name = card_title.replace(f"[{card_set_full_name}]", "").strip()
    card_name = re.sub(r"\(.*?\)", "", card_name).strip()
    if " - " in card_name:
        card_name = card_name.split(" - ")[0].strip()

    if collector_number != "" and collector_number != "0":
        if collector_number[0] == "0":
            collector_number = collector_number.replace("0", "").strip()

    try:
        card_fk = CardsInfosItem.django_model.objects.filter(
            card_info_name=card_name,
            card_info_collectors_number=collector_number
        ).first()
        return card_fk, card_serialized, card_promo, card_prerelease_promo
    except Exception as ex:
        return None


card_test = {
        "id": 7807525683394,
        "title": "Kaalia of the Vast (Borderless) (0375) [Modern Horizons 3]",
        "handle": "ecstatic-electromancer-ravnica-clue-edition",
        "body_html": "<table class=\"singles-description-table\" xmlns=\"http://www.w3.org/1999/html\">\n<tbody>\n      <tr>\n          <td>Set:</td>\n          <td>Ravnica: Clue Edition</td>\n      </tr>\n      <tr>\n          <td>Type:</td>\n          <td>Creature — Goblin Wizard</td>\n      </tr>\n      <tr>\n          <td>Rarity:</td>\n          <td>Uncommon</td>\n      </tr>\n      <tr>\n          <td>Cost:</td>\n          <td>{1}{U/R}{U/R}</td>\n      </tr>\n</tbody>\n</table>\n<div class=\"single-description-div\">\n        <div class=\"oracle-text\">\n            Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)<br>Whenever Ecstatic Electromancer enters the battlefield or attacks, you may discard a card. If you do, draw a card.\n        </div>\n        <div class=\"flavor-text\">\n            Her theories are grounded. Her experiments are not.\n        </div>\n<table class=\"singles-reverse-description-table\">\n<tbody>\n</tbody>\n</table>\n<div class=\"single-description-div\">\n</div>\n<div class=\"catalogMetaData\" style=\"visibility: hidden;\" data-cardtype=\"mtg\" data-cardid=\"58238\" data-tcgid=\"534564\" data-lastupdated=\"2024-03-06T21:10:23.015Z\">\n</div>\n</div>\n",
        "published_at": "2024-01-27T17:59:40-05:00",
        "created_at": "2024-01-27T17:59:41-05:00",
        "updated_at": "2024-05-05T11:25:47-04:00",
        "vendor": "Magic: The Gathering",
        "product_type": "MTG Single",
        "variants": [
            {
                "id": 44575633506498,
                "title": "Near Mint",
                "option1": "Near Mint",
                "option2": None,
                "option3": None,
                "sku": "MH3-366-EN-NF-1",
                "requires_shipping": True,
                "taxable": True,
                "featured_image": None,
                "available": False,
                "price": "38.90",
                "grams": 2,
                "compare_at_price": None,
                "position": 1,
                "product_id": 7955443876034,
                "created_at": "2024-05-31T10:34:10-04:00",
                "updated_at": "2024-05-31T10:43:57-04:00"
            },
        ]
}


if __name__ == "__main__":
    test = extract_card_name_and_set(card_test)