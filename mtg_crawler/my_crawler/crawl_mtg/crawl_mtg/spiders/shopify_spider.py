import scrapy
import json

from ..card_finder import extract_card_name_and_set
from .description_cleaner import cleanhtml


class ShopifySpider(scrapy.Spider, TagBuilder):
    name = "shopify"

    page = 1

    def parse(self, response):
        cards = json.loads(response.text)['products']

        for card in cards:
            if card["vendor"] == "Magic: The Gathering" and card["product_type"] == "MTG Single":
                card = extract_card_name_and_set(card)
                yield {
                    "card_foil" : self.name,
                    "card_vendor_link" : card["title"],
                    "card_available" : int(float(card["variants"][0]["price"]) * 100) if len(card["variants"]) > 0 else 0,
                    "card_price" : card["variants"][0]["available"] if len(card["variants"]) > 0 else False,
                    "card_condition_fk" : cleanhtml(card["body_html"]),
                    "card_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                    "card_langue_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                    "card_vendor_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                }

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)