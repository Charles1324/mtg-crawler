import scrapy
import json

from django.shortcuts import get_object_or_404
from scrapy.utils.reactor import install_reactor

import os
import django
import sys
sys.path.append("C:/Users/charl/mtg-crawler/mtg_crawler")
# sys.path.append("/home/SpiderKing1324/mtg-crawler/mtg_crawler")
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

from crawl_mtg.items import VendorsItem

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")

class ShopifySpider(scrapy.Spider):
    name = "shopify"
    page = 1

    element_check = 0

    custom_settings = {
            "REQUEST_FINGERPRINTER_IMPLEMENTATION": "2.7"
        }


    def parse(self, response):
        cards = json.loads(response.text)['products']

        vendors = [
            "Magic: The Gathering",
            "Wizards of the Coast",
            "Assassin's Creed",
            "Secret Lair Drop"
        ]

        product_types = [
            "MTG Single",
            "MTG Singles"
        ]

        vendor_fk = get_object_or_404(VendorsItem.django_model, vendor_web_site=self.url)

        for card in cards:
            if card["vendor"] in vendors and card["product_type"] in product_types:

                card_info_json = json.dumps(card)

                yield {
                    "vendor_fk" : vendor_fk.vendor_id,
                    "vendor_card_id" : card["id"],
                    "card_info" : card_info_json,
                    "current_page" : self.page,
                }

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)