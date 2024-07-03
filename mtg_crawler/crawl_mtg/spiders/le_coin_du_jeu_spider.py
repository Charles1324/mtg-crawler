from .shopify_spider import ShopifySpider


class LeCoinDuJeuSpider(ShopifySpider):
    name = "le_coin_du_jeu_spider"
    page = 1

    url = "https://www.lecoindujeu.ca/"
    start_urls = [
        "https://www.lecoindujeu.ca/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"