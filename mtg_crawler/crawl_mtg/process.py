from scrapy.crawler import CrawlerProcess


# Shopify spider
from spiders.la_crypte_spider import LaCrypteSpider
from spiders.abyss_game_store_spider import AbyssGameStoreSpider
from spiders.boutique_awesome_spider import BoutiqueAwesomeSpider
from spiders.card_caster_spider import CardCasterSpider
from spiders.cartes_leo_spider import CartesLeoSpider
from spiders.etb_spider import EtbSpider
from spiders.kingdom_of_the_titans_spider import KingdomOfTheTitansSpider
from spiders.le_chevalier_spider import LeChevalierSpider
from spiders.le_coin_du_jeu_spider import LeCoinDuJeuSpider
from spiders.multizone_spider import MultizoneSpider
from spiders.silver_goblin_spider import SilverGoblinSpider

# Wordpress spider


process = CrawlerProcess({
'FEED_FORMAT': 'json',
'FEED_URI': 'datae.json'
})


# Shopify spider
process.crawl(LaCrypteSpider)
process.crawl(AbyssGameStoreSpider)
process.crawl(BoutiqueAwesomeSpider)
process.crawl(CardCasterSpider)
process.crawl(CartesLeoSpider)
process.crawl(EtbSpider)
process.crawl(KingdomOfTheTitansSpider)
process.crawl(LeChevalierSpider)
process.crawl(LeCoinDuJeuSpider)
process.crawl(MultizoneSpider)
process.crawl(SilverGoblinSpider)

# Wordpress spider


process.start()