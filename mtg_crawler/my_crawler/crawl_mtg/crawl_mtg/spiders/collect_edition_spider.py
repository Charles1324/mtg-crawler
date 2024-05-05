import scrapy


class CollectEditionSpiderSpider(scrapy.Spider):
    name = "collect_edition_spider"
    allowed_domains = ["collect-edition.crystalcommerce.com"]
    start_urls = ["https://collect-edition.crystalcommerce.com/"]

    def parse(self, response):
        pass
