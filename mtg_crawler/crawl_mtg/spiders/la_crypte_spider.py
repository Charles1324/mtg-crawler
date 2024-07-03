from .shopify_spider import ShopifySpider


class LaCrypteSpider(ShopifySpider):
    name = "la_crypte_spider"
    page = 1

    url = "https://cryptmtg.com/"
    start_urls = [
        "https://cryptmtg.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"