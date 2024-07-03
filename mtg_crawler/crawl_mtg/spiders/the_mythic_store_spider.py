from .shopify_spider import ShopifySpider


class TheMythicStoreSpider(ShopifySpider):
    name = "the_mythic_store_spider"
    page = 1

    url = "https://themythicstore.com/"
    start_urls = [
        "https://themythicstore.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"