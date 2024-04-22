import scrapy


class FacetofaceSpiderSpider(scrapy.Spider):
    name = "facetoface_spider"
    allowed_domains = ["www.facetofacegames.com/magic/magic-singles/?pg=1"]
    start_urls = ["https://www.facetofacegames.com/magic/magic-singles/?pg=1"]

    def parse(self, response):
        page_num = 1
        page_num_for_path = f"?pg={page_num}"

        yield {
            "card_name" : response.xpath("//h4/text()").getall()
        }
