from .shopify_spider import ShopifySpider


class MultizoneSpider(ShopifySpider):
    name = "multizone_spider"
    page = 1

    url = "https://multizone.ca/"
    start_urls = [
        "https://multizone.ca/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"