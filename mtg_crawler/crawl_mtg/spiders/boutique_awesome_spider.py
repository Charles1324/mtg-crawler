from .shopify_spider import ShopifySpider


class BoutiqueAwesomeSpider(ShopifySpider):
    name = "boutique_awesome_spider"
    page = 1

    url = "https://www.boutiqueawesome.com/"
    start_urls = [
        "https://www.boutiqueawesome.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"