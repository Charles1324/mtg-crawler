import json
import scrapy

import os
import django
import sys
sys.path.append("C:/Users/charl/mtg-crawler/mtg_crawler")
# sys.path.append("/home/SpiderKing1324/mtg-crawler/mtg_crawler")
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

django.setup()
from crawl_mtg.items import CardsInfosItem, CardsSetsItem
from crawl_mtg.card_scryfall_frame import create_card_model


class ScryfallCardsSpider(scrapy.Spider):

    name = "scryfall_card_spider"
    page = 1

    url = "api.scryfall.com"

    set = "fdn"
    start_urls = [f"https://api.scryfall.com/cards/search?q=set:{set}&unique=prints"] # Changer l'abrv du set ici

    custom_settings = {
        'ITEM_PIPELINES': {
            'crawl_mtg.pipelines.CrawlScryfallCardPipeline': 400,
        }
    }

    def parse(self, response):

        cards = json.loads(response.text)['data']

        for card in cards:
            sf_id = card["id"]
            card_name = card['name']
            collect_number = card.get('collector_number', '000')
            layout_models = card['layout']

            if not CardsInfosItem.django_model.objects.filter(card_info_name=card_name, scryfall_id=sf_id, card_info_collectors_number=collect_number).exists() and layout_models != "art_series" and layout_models != "vanguard":
                yield create_card_model(card, layout_models)

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)



class ScryfallSetsSpider(scrapy.Spider):

    name = "scryfall_set_spider"
    page = 1

    url = "api.scryfall.com"
    start_urls = ["https://api.scryfall.com/sets/"] # Changer l'abrv du set ici

    custom_settings = {
        'ITEM_PIPELINES': {
            'crawl_mtg.pipelines.CrawlScryfallSetPipeline': 500,
        }
    }

    def parse(self, response):

        sets = json.loads(response.text)['data']

        for element in sets:
            if not CardsSetsItem.django_model.objects.filter(set_abbreviation=element["code"].lower(), set_full_name=element["name"].lower()):
                yield {
                    "set_full_name" : element["name"].lower(),
                    "set_abbreviation" : element["code"].lower()
                }