from .shopify_spider import ShopifySpider


class RedDragonSpider(ShopifySpider):
    name = "red_dragon_spider"
    page = 1

    url = "https://red-dragon.ca/"
    start_urls = [
        "https://red-dragon.ca/products.json?limit=250"
    ]
