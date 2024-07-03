from .shopify_spider import ShopifySpider


class HouseOfTheCardsSpider(ShopifySpider):
    name = "house_of_the_cards_spider"
    page = 1

    url = "https://houseofcards.ca/"
    start_urls = [
        "https://houseofcards.ca/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"