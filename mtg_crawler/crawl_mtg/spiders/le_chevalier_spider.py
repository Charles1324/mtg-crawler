from .shopify_spider import ShopifySpider


class LeChevalierSpider(ShopifySpider):
    name = "le_chevalier_spider"
    page = 1

    url = "https://boutiquelechevalier.com/"
    start_urls = [
        "https://boutiquelechevalier.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"