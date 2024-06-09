from twisted.internet import reactor, defer
from scrapy.crawler import CrawlerRunner
from scrapy.utils.log import configure_logging
from scrapy.utils.project import get_project_settings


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


settings = get_project_settings()
configure_logging(settings)
runner = CrawlerRunner(settings)


# Shopify spider
def crawl():
    yield runner.crawl(LaCrypteSpider)
    yield runner.crawl(AbyssGameStoreSpider)
    yield runner.crawl(BoutiqueAwesomeSpider)
    yield runner.crawl(CardCasterSpider)
    yield runner.crawl(CartesLeoSpider)
    yield runner.crawl(EtbSpider)
    yield runner.crawl(KingdomOfTheTitansSpider)
    yield runner.crawl(LeChevalierSpider)
    yield runner.crawl(LeCoinDuJeuSpider)
    yield runner.crawl(MultizoneSpider)
    yield runner.crawl(SilverGoblinSpider)
    reactor.stop()

# Wordpress spider


crawl()
reactor.run()