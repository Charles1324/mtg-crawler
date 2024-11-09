import scrapy
import json

from django.shortcuts import get_object_or_404
from scrapy.utils.reactor import install_reactor

import os
import django
import sys
sys.path.append("/home/SpiderKing1324/mtg-crawler/mtg_crawler")
os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
django.setup()

from crawl_mtg.card_condition import card_condition
from crawl_mtg.card_finder import extract_card_name_and_set

from crawl_mtg.items import VendorsItem

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")

class ShopifySpider(scrapy.Spider):
    name = "shopify"
    page = 1

    element_check = 0

    custom_settings = {
            "REQUEST_FINGERPRINTER_IMPLEMENTATION": "2.7"
        }

    def create_card_item(self, card_info, card_serialized, card_textured, card_promo, card_prerelease_promo, card_handle, variant, available=True):
        try:
            vendor_fk = get_object_or_404(VendorsItem.django_model, vendor_web_site=self.url)
            is_foil, card_condition_fk, language = card_condition(variant["title"])
            second_id = f"{card_info.card_info_id}-{vendor_fk.vendor_id}-{language.language_id}-{1 if is_foil else 0}-{1 if card_serialized else 0}-{1 if card_textured else 0}-{1 if card_promo else 0}-{1 if card_prerelease_promo else 0}"

            return {
                    "second_id" : second_id,
                    "card_foil" : is_foil,
                    "card_serialized" : card_serialized,
                    "card_textured" : card_textured,
                    "card_promo" : card_promo,
                    "card_prerelease_promo" : card_prerelease_promo,
                    "card_vendor_link" : self.url + "products/" + card_handle + "?variant=" + str(variant["id"]),
                    "card_available" : available,
                    "card_price" : float(variant["price"]),
                    "card_condition_fk" : card_condition_fk,
                    "card_fk" : card_info,
                    "card_langue_fk" : language,
                    "card_vendor_fk" : vendor_fk,
                    "current_page" : self.page,
                }
        except Exception as ex:
            self.logger.error(f"Error creating card item: {ex}, {variant['title']}")
            return

    def find_variant(self, variants, foil, first=False):
        for variant in variants:
            if (foil and "Foil" in variant["title"]) or (not foil and "Foil" not in variant["title"]) and variant["price"] != "0":
                if first or variant["available"]:
                    return variant
        return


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

        for card in cards:
            if card["vendor"] in vendors and card["product_type"] in product_types:
                card_info, card_serialized, card_promo, card_prerelease_promo = extract_card_name_and_set(card)

                if card_info:
                    card_handle = card["handle"]

                    card_textured = False

                    if "Textured" in card["title"]:
                        card_textured = True

                    variants = card["variants"]

                    none_foil_variant = self.find_variant(variants, foil=False)
                    foil_variant = self.find_variant(variants, foil=True)

                    if none_foil_variant:
                        yield self.create_card_item(card_info, card_serialized, card_textured, card_promo, card_prerelease_promo, card_handle, none_foil_variant)

                    elif variants:
                        first_variant = variants[0]
                        if "Foil" not in first_variant["title"]:
                            yield self.create_card_item(card_info, card_serialized, card_textured, card_promo, card_prerelease_promo, card_handle, first_variant, available=False)


                    if foil_variant:
                        yield self.create_card_item(card_info, card_serialized, card_textured, card_promo, card_prerelease_promo, card_handle, foil_variant)

                    elif variants:
                        first_foil_variant = self.find_variant(variants, foil=True, first=True)
                        if first_foil_variant:
                            yield self.create_card_item(card_info, card_serialized, card_textured, card_promo, card_prerelease_promo, card_handle, first_foil_variant, available=False)

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)