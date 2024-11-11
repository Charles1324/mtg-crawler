import json
import sys
import mysql.connector

import re

from data_pipeline import data_pipeline

BULK_MAX = 1000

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

    cur, conn = connection()

    if not cur or not conn:
        print("Erreur de connexion à la base de données.")
        return None, None, None

    select_language_query = """SELECT * FROM language WHERE language_abbreviation = %s"""

    try:
        cur.execute(select_language_query, (language_map[language_key],))
        card_language = cur.fetchone()
    except mysql.connector.Error as err:
        print(f"Erreur lors de la récupération du langage: {err}")
        disconnect(cur, conn)
        return None, None, None

    # Nettoyer la condition en supprimant la langue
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

    select_condition_query = "SELECT * FROM cards_conditions WHERE `condition` = %s"

    try:
        cur.execute(select_condition_query, (condition,))
        card_condition = cur.fetchone()
        if not card_condition:
            print(f"Aucune condition trouvée pour {condition}")
            disconnect(cur, conn)
            return None, None, card_language
    except mysql.connector.Error as err:
        print(f"Erreur lors de l'exécution de la requête SQL pour la condition: {err}")
        disconnect(cur, conn)
        return None, None, card_language

    disconnect(cur, conn)

    return is_foil, card_condition, card_language



def create_card_item(vendor_fk, card_item):
    try:
        cur, conn = connection()

        vendor_select_query = "SELECT * FROM vendors WHERE vendor_id = %s"

        cur.execute(vendor_select_query, (vendor_fk,))

        vendor = cur.fetchone()

        vendor_fk = vendor[0]

        is_foil, card_condition_item, card_language_item = card_condition(card_item["variant"]["title"])
        second_id = f"{card_item["card_info"][0]}-{vendor_fk}-{card_language_item[0]}-{1 if is_foil else 0}-{1 if card_item["card_serialized"] else 0}-{1 if card_item["card_textured"] else 0}-{1 if card_item["card_promo"] else 0}-{1 if card_item["card_prerelease_promo"] else 0}"

        disconnect(cur, conn)

        return {
                "second_id" : second_id,
                "card_foil" : is_foil,
                "card_serialized" : card_item["card_serialized"],
                "card_textured" : card_item["card_textured"],
                "card_promo" : card_item["card_promo"],
                "card_prerelease_promo" : card_item["card_prerelease_promo"],
                "card_vendor_link" : vendor[2] + "products/" + card_item["card_handle"] + "?variant=" + str(card_item["variant"]["id"]),
                "card_available" : card_item["available"],
                "card_price" : float(card_item["variant"]["price"]),
                "card_condition_fk" : card_condition_item[0],
                "card_fk" : card_item["card_info"][0],
                "card_langue_fk" : card_language_item[0],
                "card_vendor_fk" : vendor_fk,
            }
    except Exception as ex:
        print(f"Error creating card item: {ex}, {card_item["variant"]}")
        disconnect(cur, conn)
        return


def connection():
    try:
        conn = mysql.connector.connect(
                        host = "localhost",
                        user = "root",
                        password = "",
                        database = "mtg_crawler"
                    )

        cur = conn.cursor(buffered=True)

        return cur, conn
    except Exception as e:
        print(f"Error connecting to MySQL: {e}", flush=True)

    return None, None



def disconnect(cur, conn):
    cur.close()
    conn.close()



def process_data(vendor_fk):
    card_treated = 0

    cards_to_add = []

    cur, conn = connection()

    if cur != None and conn != None:

        select_query = "SELECT card_info FROM vendor_cards WHERE vendor_fk = %s"

        cur.execute(select_query, (vendor_fk,))

        results = cur.fetchall()

        all_data_cards = []
        for result in results:
            all_data_cards.append(json.loads(result[0]))

        disconnect(cur, conn)
    else:
        print("connection à la bd impossible !")

    for card in all_data_cards:

        card_info, card_serialized, card_promo, card_prerelease_promo = extract_card_name_and_set(card)

        if card_info:
            card_handle = card["handle"]

            card_textured = False

            if "Textured" in card["title"]:
                card_textured = True

            variants = card["variants"]

            none_foil_variant = find_variant(variants, foil=False)
            foil_variant = find_variant(variants, foil=True)

            for_create_card_item = {
                "card_info" : card_info,
                "card_serialized" : card_serialized,
                "card_textured" : card_textured,
                "card_promo" : card_promo,
                "card_prerelease_promo" : card_prerelease_promo,
                "card_handle" : card_handle,
                "variant" : None,
                "available" : True
            }


            # NONE FOIL CARD
            if none_foil_variant:
                for_create_card_item["variant"] = none_foil_variant
                cards_to_add.append(create_card_item(vendor_fk, for_create_card_item))

            elif variants:
                first_variant = variants[0]
                if "Foil" not in first_variant["title"]:
                    for_create_card_item["variant"] = first_variant
                    for_create_card_item["available"] = False
                    cards_to_add.append(create_card_item(vendor_fk, for_create_card_item))


            # FOIL CARD
            if foil_variant:
                for_create_card_item["variant"] = foil_variant
                cards_to_add.append(create_card_item(vendor_fk, for_create_card_item))

            elif variants:
                first_foil_variant = find_variant(variants, foil=True, first=True)
                if first_foil_variant:
                    for_create_card_item["variant"] = first_foil_variant
                    for_create_card_item["available"] = False
                    cards_to_add.append(create_card_item(vendor_fk, for_create_card_item))


            if len(cards_to_add) >= BULK_MAX:
                data_pipeline(cards_to_add)
                card_treated = card_treated + len(cards_to_add)
                print(card_treated)
                cards_to_add = []

    if cards_to_add:
        data_pipeline(cards_to_add)
        card_treated = card_treated + len(cards_to_add)
        print("FIN")
        print(card_treated)
        print("FIN")
        cards_to_add = []


def find_variant(variants, foil, first=False):
        for variant in variants:
            if (foil and "Foil" in variant["title"]) or (not foil and "Foil" not in variant["title"]) and variant["price"] != "0":
                if first or variant["available"]:
                    return variant
        return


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
        cur, conn = connection()

        query = """
            SELECT *
            FROM cards_infos
            WHERE card_info_name = %s
            AND card_info_collectors_number = %s
            LIMIT 1;
            """
        
        cur.execute(query, (card_name, collector_number,))

        card_fk = cur.fetchone()

        disconnect(cur, conn)
        return card_fk, card_serialized, card_promo, card_prerelease_promo
    except Exception as ex:
        disconnect(cur, conn)
        return None, None, None, None



if __name__ == "__main__":
    # Capture des arguments de la ligne de commande
    if len(sys.argv) > 1:
        function_name = sys.argv[1]
        vendor_fk = sys.argv[2] if len(sys.argv) > 2 else None

        if function_name == "process_data" and vendor_fk:
            process_data(vendor_fk)