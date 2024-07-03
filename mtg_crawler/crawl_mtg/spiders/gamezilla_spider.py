from .shopify_spider import ShopifySpider


class GamezillaSpider(ShopifySpider):
    name = "gamezilla_spider"
    page = 1

    url = "https://gamezilla.ca/"
    start_urls = [
        "https://gamezilla.ca/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"