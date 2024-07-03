from .shopify_spider import ShopifySpider


class AbyssGameStoreSpider(ShopifySpider):
    name = "abyss_game_store_spider"
    page = 1

    url = "https://www.abyssgamestore.com/"
    start_urls = [
        "https://www.abyssgamestore.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"