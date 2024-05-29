from scrapy.crawler import CrawlerProcess


# Shopify spider
from spiders.la_crypte_spider import LaCrypteSpider

# Wordpress spider


process = CrawlerProcess({
'FEED_FORMAT': 'json',
'FEED_URI': 'datae.json'
})


# Shopify spider
process.crawl(LaCrypteSpider)

# Wordpress spider


process.start()