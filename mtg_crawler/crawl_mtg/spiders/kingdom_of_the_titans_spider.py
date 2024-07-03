from .shopify_spider import ShopifySpider


class KingdomOfTheTitansSpider(ShopifySpider):
    name = "kingdom_of_the_titans_spider"
    page = 1

    url = "https://kingdomtitans.cards/"
    start_urls = [
        "https://kingdomtitans.cards/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"