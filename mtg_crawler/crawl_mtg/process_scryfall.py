import logging
from twisted.internet import reactor, defer
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from scrapy.utils.reactor import install_reactor

# Shopify spider
from spiders.scryfall_spider import ScryfallCardsSpider
from spiders.scryfall_spider import ScryfallSetsSpider


logging.getLogger('scrapy').setLevel(logging.DEBUG)
logging.getLogger('scrapy').propagate = False

logging.getLogger("paramiko.transport").setLevel(logging.WARNING)

install_reactor("twisted.internet.asyncioreactor.AsyncioSelectorReactor")


settings = get_project_settings()
process = CrawlerProcess(settings)


all_spiders = [
    ScryfallCardsSpider, ScryfallSetsSpider
]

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