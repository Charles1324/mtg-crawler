

def extract_card_name_and_set(card):
    card_fk = 0
    card_title = card["title"]
    card_name = ""
    card_set_full_name = ""
    
    # Trouver le nom de l'ensemble entre '[' et ']'
    start_index = card_title.find("[") + 1
    end_index = card_title.find("]")
    card_set_full_name = card_title[start_index:end_index]

    # Trouver le nom de la carte en supprimant le nom de l'ensemble du titre de la carte
    card_name = card_title.replace(f"[{card_set_full_name}]", "").strip()

    print(card_set_full_name)
    print(card_name)
    return card_fk

card_test = {
      "id": 7807525683394,
      "title": "Ecstatic Electromancer [Ravnica: Clue Edition]",
      "handle": "ecstatic-electromancer-ravnica-clue-edition",
      "body_html": "<table class=\"singles-description-table\" xmlns=\"http://www.w3.org/1999/html\">\n<tbody>\n      <tr>\n          <td>Set:</td>\n          <td>Ravnica: Clue Edition</td>\n      </tr>\n      <tr>\n          <td>Type:</td>\n          <td>Creature — Goblin Wizard</td>\n      </tr>\n      <tr>\n          <td>Rarity:</td>\n          <td>Uncommon</td>\n      </tr>\n      <tr>\n          <td>Cost:</td>\n          <td>{1}{U/R}{U/R}</td>\n      </tr>\n</tbody>\n</table>\n<div class=\"single-description-div\">\n        <div class=\"oracle-text\">\n            Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)<br>Whenever Ecstatic Electromancer enters the battlefield or attacks, you may discard a card. If you do, draw a card.\n        </div>\n        <div class=\"flavor-text\">\n            Her theories are grounded. Her experiments are not.\n        </div>\n<table class=\"singles-reverse-description-table\">\n<tbody>\n</tbody>\n</table>\n<div class=\"single-description-div\">\n</div>\n<div class=\"catalogMetaData\" style=\"visibility: hidden;\" data-cardtype=\"mtg\" data-cardid=\"58238\" data-tcgid=\"534564\" data-lastupdated=\"2024-03-06T21:10:23.015Z\">\n</div>\n</div>\n",
      "published_at": "2024-01-27T17:59:40-05:00",
      "created_at": "2024-01-27T17:59:41-05:00",
      "updated_at": "2024-05-05T11:25:47-04:00",
      "vendor": "Magic: The Gathering",
      "product_type": "MTG Single",
}


if __name__ == "__main__":
    test = extract_card_name_and_set(card_test)