import mysql
import scrapy
import json
# from MySQLdb import InterfaceError

# from django.shortcuts import get_object_or_404
from scrapy.utils.reactor import install_reactor

# import os
# import django
# import sys
# sys.path.append("/home/SpiderKing1324/mtg-crawler/mtg_crawler")
# os.environ["DJANGO_SETTINGS_MODULE"] = "mtg_crawler.settings"
# django.setup()

# from crawl_mtg.items import VendorsItem

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")

class ShopifySpider(scrapy.Spider):
    name = "shopify"
    page = 1

    element_check = 0

    custom_settings = {
            "REQUEST_FINGERPRINTER_IMPLEMENTATION": "2.7"
        }


    # def safe_get_vendor(vendor_model, vendor_url):
    #     try:
    #         return get_object_or_404(vendor_model, vendor_web_site=vendor_url)
    #     except InterfaceError:
    #         # Reconnecter la base de données si déconnectée
    #         from django.db import connection
    #         connection.close()  # Fermer l’ancienne connexion
    #         return get_object_or_404(vendor_model, vendor_web_site=vendor_url)


    def fetch_single_result(self, query, params):
        cur, conn = self.connection()
        if not cur or not conn:
            return None
        try:
            cur.execute(query, params)
            return cur.fetchone()
        except mysql.connector.Error as err:
            print(f"Database error: {err}")
        finally:
            self.disconnect(cur, conn)


    def connection(self):
        try:
            conn = mysql.connector.connect(
                host = "SpiderKing1324.mysql.pythonanywhere-services.com",
                user = "SpiderKing1324",
                password = "3sGm47Ssa_q@3_X0",
                database = "SpiderKing1324$mtg_crawler"
            )

            return conn.cursor(buffered=True), conn
        except mysql.connector.Error as e:
            print(f"(fetch_single_result(self, query, params) - shopify_ spider.py) Error connecting to MySQL: {e}", flush=True)

        return None, None


    def disconnect(self, cur, conn):
        if cur:
            cur.close()
        if conn:
            conn.close()
            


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
        
        vendor_fk = self.fetch_single_result("SELECT vendor_id FROM vendors WHERE vendor_web_site = %s", (self.url,))
        # vendor_fk = self.safe_get_vendor(VendorsItem.django_model, self.url)

        for card in cards:
            if card["vendor"] in vendors and card["product_type"] in product_types:

                card_info_json = json.dumps(card)

                yield {
                    "vendor_fk" : vendor_fk[0],
                    "vendor_card_id" : card["id"],
                    "card_info" : card_info_json,
                    "current_page" : self.page,
                }

        self.page += 1

        if len(cards) > 0:
            url = f"{self.start_urls[0]}&page={self.page}"
            yield scrapy.Request(url=url, callback=self.parse)