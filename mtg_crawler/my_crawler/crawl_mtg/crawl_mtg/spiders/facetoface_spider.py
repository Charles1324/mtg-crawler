import scrapy


class FacetofaceSpiderSpider(scrapy.Spider):
    name = "facetoface_spider"
    allowed_domains = ["www.facetofacegames.com"]
    start_urls = ["https://www.facetofacegames.com/"]

    def parse(self, response):
        pass
