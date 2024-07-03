import logging
from twisted.internet import reactor
from scrapy.crawler import CrawlerProcess
from scrapy.utils.log import configure_logging
from scrapy.utils.project import get_project_settings
from scrapy.utils.reactor import install_reactor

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
from spiders.gamezilla_spider import GamezillaSpider
from spiders.house_of_the_cards_spider import HouseOfTheCardsSpider
from spiders.north_of_exile_games_spider import NorthOfExileGamesSpider
from spiders.red_dragon_spider import RedDragonSpider
from spiders.the_mythic_store_spider import TheMythicStoreSpider
from spiders.three_dragons_spider import ThreeDragonsSpider
from spiders.vortex_games_spider import VortexGamesSpider

from spiders.scryfall_spider import ScryfallCardsSpider
from spiders.scryfall_spider import ScryfallSetsSpider

logging.getLogger('scrapy').setLevel(logging.WARNING)
logging.getLogger('scrapy').propagate = False

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")

# Wordpress spider

settings = get_project_settings()
process = CrawlerProcess(settings)

# Shopify spider
# process.crawl(LaCrypteSpider)
# process.crawl(AbyssGameStoreSpider)
# # await runner.crawl(BoutiqueAwesomeSpider)
# process.crawl(CardCasterSpider)
# process.crawl(CartesLeoSpider)
# process.crawl(EtbSpider)
# process.crawl(KingdomOfTheTitansSpider)
# process.crawl(LeChevalierSpider)
# process.crawl(LeCoinDuJeuSpider)
# process.crawl(MultizoneSpider)
# process.crawl(SilverGoblinSpider)
# #process.crawl(GamezillaSpider)
# process.crawl(HouseOfTheCardsSpider)
# process.crawl(NorthOfExileGamesSpider)
# process.crawl(RedDragonSpider)
# process.crawl(TheMythicStoreSpider)
process.crawl(ThreeDragonsSpider)
# process.crawl(VortexGamesSpider)

# process.crawl(ScryfallCardsSpider)
# process.crawl(ScryfallSetsSpider)


# Wordpress spider


process.start()