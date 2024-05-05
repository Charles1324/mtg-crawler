import time
from scrapy_selenium import SeleniumRequest
import scrapy


class FacetofaceSpiderSpider(scrapy.Spider):
    name = "facetoface_spider"

    def start_requests(self):
        # url = "https://facetofacegames.com/"
        url = "https://facetofacegames.com/magic/magic-singles/?pg=1"
        # url = "https://www.facetofacegames.com/sol-ring-245-universes-beyond-doctor-who/"
        yield SeleniumRequest(url=url, callback=self.parse, wait_time=10)

    def parse(self, response):
        page_num = 1
        page_num_for_path = f"?pg={page_num}"

        time.sleep(60)

        for product in response.css("h4"):
            print("*"*100)
            print(product)
            print("*"*100)
            card_name = product.css("h4").get()

            yield {
                "card_name" : card_name
            }

        # for product in response.css("tr.row-Nom"):
        #     print("*"*100)
        #     print(product.css("td div::text").get())
        #     print("*"*100)
        #     card_name = product.css(".hawk-results__hawk-contentTitle::text").get()

        #     yield {
        #         "card_name" : card_name
        #     }

