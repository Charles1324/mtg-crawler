from .shopify_spider import ShopifySpider


class NorthOfExileGamesSpider(ShopifySpider):
    name = "north_of_exile_games_spider"
    page = 1

    url = "https://northofexilegames.com/"
    start_urls = [
        "https://northofexilegames.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"