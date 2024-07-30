from .shopify_spider import ShopifySpider


class CartesLeoSpider(ShopifySpider):
    name = "cartes_leo_spider"
    page = 1

    url = "https://cartesleo.ca/"
    start_urls = [
        "https://cartesleo.ca/products.json?limit=250"
    ]
