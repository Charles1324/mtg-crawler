from .shopify_spider import ShopifySpider


class ThreeDragonsSpider(ShopifySpider):
    name = "three_dragons"
    page = 1

    url = "https://www.3dragons.ca/"
    start_urls = [
        "https://www.3dragons.ca/products.json?limit=200"
    ]

    vendor = "Wizards of the Coast"
    product_type = "MTG Singles"