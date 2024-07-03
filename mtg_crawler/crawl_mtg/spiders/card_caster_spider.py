from .shopify_spider import ShopifySpider


class CardCasterSpider(ShopifySpider):
    name = "card_caster_spider"
    page = 1

    url = "https://cardcastergames.com/"
    start_urls = [
        "https://cardcastergames.com/products.json?limit=200"
    ]

    vendor = "Magic: The Gathering"
    product_type = "MTG Single"