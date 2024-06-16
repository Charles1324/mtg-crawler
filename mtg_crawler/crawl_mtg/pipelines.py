# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import mysql.connector


class CrawlMtgPipeline(object):
    
    def __init__(self) -> None:
        self.conn = mysql.connector.connect(
            host = "localhost",
            user = "root",
            database = "mtg_crawler"
        )

        self.cur = self.conn.cursor()

    def process_item(self, item, spider):

        self.cur.execute("""SELECT * FROM cards WHERE card_fk = %s AND card_vendor_fk = %s AND card_langue_fk = %s AND card_foil = %s""", (
            item['card_fk'].card_info_id,
            item['card_vendor_fk'].vendor_id,
            item['card_langue_fk'].language_id,
            item['card_foil']
        ))
        result = self.cur.fetchone()

        if result:
            actual_condition = result[5]
            actual_price = result[4]
            actual_available = result[3]
            card_condition = item["card_condition_fk"].condition_id
            card_price = item["card_price"]
            card_available = item["card_available"]

            if card_price != actual_price or card_available != actual_available or card_condition != actual_condition:
                self.cur.execute(""" UPDATE cards SET card_price = %s AND card_available = %s AND card_condition_fk = %s AND card_vendor_link = %s WHERE card_id = %s""", (
                    item["card_price"],
                    item["card_available"],
                    item["card_condition_fk"].condition_id,
                    item["card_vendor_link"],
                    result[0]
                ))
                # spider.logger.warn("Price update: %s" % item['card_fk'].card_info_name)
                print("-"*50)
                print("Price UPDATE: %s" % item['card_fk'].card_info_name)
                print("-"*50)
            else:
                # spider.logger.warn("Item already in database: %s" % item['card_fk'].card_info_name)
                print("-"*50)
                print("Item ALREADY in database: %s" % item['card_fk'].card_info_name)
                print("-"*50)

        else:
            self.cur.execute(""" INSERT INTO cards (card_foil, card_vendor_link, card_available, card_price, card_condition_fk, card_fk, card_langue_fk, card_vendor_fk) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""", (
                item["card_foil"],
                item["card_vendor_link"],
                item["card_available"],
                item["card_price"],
                item["card_condition_fk"].condition_id,
                item["card_fk"].card_info_id,
                item["card_langue_fk"].language_id,
                item["card_vendor_fk"].vendor_id,
            ))
            self.conn.commit()
            print("-"*50)
            print("Item ADD in database: %s" % item['card_fk'].card_info_name)
            print("-"*50)
        
        return item


    def close_spider(self, spider):
        ## Close cursor & connection to database 
        self.cur.close()
        self.conn.close()
