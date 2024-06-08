from .shopify_spider import ShopifySpider


class EtbSpider(ShopifySpider):
    name = "etb_spider"
    page = 1

    url = "https://enterthebattlefield.ca/"
    start_urls = [
        "https://enterthebattlefield.ca/products.json?limit=200"
    ]
