import scrapy
import json
import asgiref

from ..card_finder import extract_card_name_and_set
from crawl_mtg.items import CrawlMtgItem
from home.models import CardsInfos
from asgiref.sync import sync_to_async

class ShopifySpider(scrapy.Spider):
    name = "shopify"
    
    page = 1

    async def get_cards_infos_async(self):
        return await sync_to_async(list)(CardsInfos.objects.all())

    async def parse(self, response):
        cards = json.loads(response.text)['products']
        test = CrawlMtgItem()
        test2 = await self.get_cards_infos_async()

        num = 0

        for t in test2:
            print("*"*100)
            print(t.card_info_name)
            print("*"*100)
            num+=1
            if num == 10:
                break
        
        for card in cards:
            break
            if card["vendor"] == "Magic: The Gathering" and card["product_type"] == "MTG Single":
                # card = extract_card_name_and_set(card)
                
                yield {
                    "card_foil" : self.name,
                    "card_vendor_link" : card["title"],
                    "card_available" : int(float(card["variants"][0]["price"]) * 100) if len(card["variants"]) > 0 else 0,
                    "card_price" : card["variants"][0]["available"] if len(card["variants"]) > 0 else False,
                    "card_condition_fk" : card["variants"],
                    "card_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                    "card_langue_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                    "card_vendor_fk" : card["images"][0]['src'] if len(card["images"]) > 0 else None,
                }

        # self.page += 1

        # if len(cards) > 0:
        #     url = f"{self.start_urls[0]}&page={self.page}"
        #     yield scrapy.Request(url=url, callback=self.parse)