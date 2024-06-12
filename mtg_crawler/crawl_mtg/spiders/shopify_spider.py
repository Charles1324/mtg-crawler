import scrapy
import json

from asgiref.sync import sync_to_async
from django.shortcuts import get_object_or_404
from scrapy.utils.reactor import install_reactor

import os
import django
import sys
sys.path.append("C:/Users/charl/OneDrive/Bureau/mtg-crawler/mtg_crawler")
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

from crawl_mtg.card_condition import card_condition
from crawl_mtg.card_finder import extract_card_name_and_set

from crawl_mtg.items import VendorsItem

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")

class ShopifySpider(scrapy.Spider):
    name = "shopify"
    page = 1

    

    async def parse(self, response):
        cards = json.loads(response.text)['products']

        for card in cards:
            if card["vendor"] == "Magic: The Gathering" and card["product_type"] == "MTG Single":
                card_info = extract_card_name_and_set(card)
                card_handle = card["handle"]

                if card_info != None:
                    for variant in card["variants"]:
                        try:
                            vendor_fk = get_object_or_404(VendorsItem.django_model, vendor_web_site=self.url)
                            card_vendor_link = self.url + "products/" + card_handle + "?variant=" + str(variant["id"])
                            is_foil, card_condition_fk, language = card_condition(variant["title"])

                            yield {
                                "card_foil" : is_foil,
                                "card_vendor_link" : card_vendor_link,
                                "card_available" : variant["available"],
                                "card_price" : float(variant["price"]),
                                "card_condition_fk" : card_condition_fk,
                                "card_fk" : card_info,
                                "card_langue_fk" : language,
                                "card_vendor_fk" : vendor_fk,
                            }
                        except Exception as ex:
                            print("*"*100)
                            print(ex)
                            print(card["title"])
                            print("*"*100)

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)