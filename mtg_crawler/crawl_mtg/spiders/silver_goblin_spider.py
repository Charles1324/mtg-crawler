from .shopify_spider import ShopifySpider


class SilverGoblinSpider(ShopifySpider):
    name = "silver_goblin_spider"
    page = 1

    url = "https://silvergoblin.cards/"
    start_urls = [
        "https://silvergoblin.cards/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"