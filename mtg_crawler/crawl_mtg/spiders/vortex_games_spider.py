from .shopify_spider import ShopifySpider


class VortexGamesSpider(ShopifySpider):
    name = "vortex_games_spider"
    page = 1

    url = "https://vortexgames.ca/"
    start_urls = [
        "https://vortexgames.ca/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"