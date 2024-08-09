import logging
from twisted.internet import reactor, defer
from scrapy.crawler import CrawlerProcess
from scrapy.utils.log import configure_logging
from scrapy.utils.project import get_project_settings
from scrapy.utils.reactor import install_reactor

# Shopify spider
from spiders.la_crypte_spider import LaCrypteSpider
from spiders.abyss_game_store_spider import AbyssGameStoreSpider
from spiders.card_caster_spider import CardCasterSpider
from spiders.etb_spider import EtbSpider
from spiders.kingdom_of_the_titans_spider import KingdomOfTheTitansSpider
from spiders.le_chevalier_spider import LeChevalierSpider
from spiders.le_coin_du_jeu_spider import LeCoinDuJeuSpider
from spiders.multizone_spider import MultizoneSpider
from spiders.silver_goblin_spider import SilverGoblinSpider
from spiders.house_of_the_cards_spider import HouseOfTheCardsSpider
from spiders.red_dragon_spider import RedDragonSpider
from spiders.the_mythic_store_spider import TheMythicStoreSpider
from spiders.three_dragons_spider import ThreeDragonsSpider
from spiders.vortex_games_spider import VortexGamesSpider
from spiders.boutique_awesome_spider import BoutiqueAwesomeSpider
from spiders.gamezilla_spider import GamezillaSpider
#from spiders.north_of_exile_games_spider import NorthOfExileGamesSpider # !!!!!!!! A fermer définitivement !!!!!!!!
#from spiders.cartes_leo_spider import CartesLeoSpider # Ne souhaite pas être sur MTG Crawler "Qu'il mange un cris de char de marde!" - 2024/07/05 (S'il souhait revenir il va devoir $$$$)

from spiders.scryfall_spider import ScryfallCardsSpider
from spiders.scryfall_spider import ScryfallSetsSpider


logging.getLogger('scrapy').setLevel(logging.DEBUG)
logging.getLogger('scrapy').propagate = False

logging.getLogger("paramiko.transport").setLevel(logging.WARNING)

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")


settings = get_project_settings()
process = CrawlerProcess(settings)

all_spiders = [
    ThreeDragonsSpider, SilverGoblinSpider,
    MultizoneSpider, LaCrypteSpider,
    TheMythicStoreSpider, RedDragonSpider,
    HouseOfTheCardsSpider, LeCoinDuJeuSpider,
    LeChevalierSpider, KingdomOfTheTitansSpider,
    EtbSpider, CardCasterSpider,
    AbyssGameStoreSpider, VortexGamesSpider,
]

#all_spiders = [
#    ScryfallCardsSpider, ScryfallSetsSpider
#]

batch_size = 2

@defer.inlineCallbacks
def run_batches():
    for i in range(0, len(all_spiders), batch_size):
        batch = all_spiders[i:i + batch_size]
        print(f"Running batch: {[spider.__name__ for spider in batch]}", flush=True)
        for spider in batch:
            process.crawl(spider)
        yield process.join()

    reactor.stop()

if __name__ == '__main__':
    reactor.callWhenRunning(run_batches)
    reactor.run()