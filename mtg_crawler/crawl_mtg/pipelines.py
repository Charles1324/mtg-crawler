# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import mysql.connector
from mysql.connector import Error, InterfaceError

class CrawlMtgPipeline(object):

    def __init__(self):
        self.connect()
        self.prepare_statements()

    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host = "localhost",
                user = "root",
                database = "mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.items_to_update = []
            self.items_to_add = []
            self.items_is_update = 0
            self.items_is_add = 0
            self.num_bulk = 500
        except Exception as e:
            print(f"Error connecting to MySQL: {e}")

    def reconnect(self):
        try:
            self.conn.ping(reconnect=True, attempts=3, delay=5)
        except InterfaceError as e:
            print(f"Reconnecting to MySQL: {e}")
            self.connect()
        except Error as e:
            print(f"Error pinging MySQL: {e}")
            self.connect()

    def prepare_statements(self):
        # Preparing the SELECT statement
        self.select_query = """
            SELECT card_id, card_condition_fk, card_price, card_available 
            FROM cards 
            WHERE card_fk = %s 
            AND card_vendor_fk = %s 
            AND card_langue_fk = %s 
            AND card_foil = %s 
            AND card_serialized = %s 
            AND card_textured = %s 
            AND card_promo = %s 
            AND card_prerelease_promo = %s
        """

    def process_item(self, item, spider):
        try:
            self.reconnect()
            self.cur.execute(self.select_query, (
                item['card_fk'].card_info_id,
                item['card_vendor_fk'].vendor_id,
                item['card_langue_fk'].language_id,
                item['card_foil'],
                item['card_serialized'],
                item['card_textured'],
                item['card_promo'],
                item['card_prerelease_promo'],
            ))
            result = self.cur.fetchone()
        except Exception as e:
            spider.logger.error(f"Error processing item: {e}")
            return item

        if result:
            actual_condition = result[1]
            actual_price = result[2]
            actual_available = result[3]

            if item["card_price"] != actual_price or item["card_available"] != actual_available or item["card_condition_fk"].condition_id != actual_condition:
                self.items_to_update.append([item, result])

                if len(self.items_to_update) >= self.num_bulk:
                    self.items_is_update += len(self.items_to_update)
                    self.bulk_update()

        else:
            self.items_to_add.append(item)

            if len(self.items_to_add) >= self.num_bulk:
                self.items_is_add += len(self.items_to_add)
                self.bulk_add()

        return item


    def bulk_update(self):
        if not self.items_to_update:
            return

        try:
            update_query = """
                UPDATE cards SET card_price = %s, card_available = %s, card_condition_fk = %s, card_vendor_link = %s WHERE card_id = %s
            """

            vendor = ""

            for item, result in self.items_to_update:
                new_price = item["card_price"]
                is_available = item["card_available"]
                condition_id = item["card_condition_fk"].condition_id
                card_vendor_link = item["card_vendor_link"]
                card_id = result[0]

                vendor = item['card_vendor_fk'].vendor_name

                self.reconnect()
                self.cur.execute(update_query, (
                    new_price,
                    is_available,
                    condition_id,
                    card_vendor_link,
                    card_id
                ))


            self.conn.commit()
            self.items_to_update.clear()
            print("-"*50)
            print(f"UPDATE : GOOD - {self.items_is_update} - {vendor}")
            print("-"*50)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100)
            print(f"Error during bulk update: {e}")
            print("*"*100)

    def bulk_add(self):
        if not self.items_to_add:
            return

        try:
            add_query = """INSERT INTO cards (card_foil, card_serialized, card_textured, card_promo, card_prerelease_promo, card_vendor_link, card_available, card_price, card_condition_fk, card_fk, card_langue_fk, card_vendor_fk) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

            vendor = ""

            for item in self.items_to_add:
                is_foil = item["card_foil"]
                card_serialized = item["card_serialized"]
                card_textured = item["card_textured"]
                card_promo = item["card_promo"]
                card_prerelease_promo = item["card_prerelease_promo"]
                card_vendor_link = item["card_vendor_link"]
                is_available = item["card_available"]
                price = item["card_price"]
                condition_id = item["card_condition_fk"].condition_id
                card_fk = item["card_fk"].card_info_id
                card_langue_fk= item["card_langue_fk"].language_id
                card_vendor_fk = item["card_vendor_fk"].vendor_id

                vendor = item['card_vendor_fk'].vendor_name

                self.reconnect()
                self.cur.execute(add_query, (
                    is_foil,
                    card_serialized,
                    card_textured,
                    card_promo,
                    card_prerelease_promo,
                    card_vendor_link,
                    is_available,
                    price,
                    condition_id,
                    card_fk,
                    card_langue_fk,
                    card_vendor_fk,
                ))


            self.conn.commit()
            self.items_to_add.clear()
            print("-"*50)
            print(f"ADD : GOOD - {self.items_is_add} - {vendor}")
            print("-"*50)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100)
            print(f"Error during bulk add: {e}")
            print("*"*100)

    def close_spider(self, spider):
        if len(self.items_to_update) > 0:
            self.items_is_update += len(self.items_to_update)
            self.bulk_update()
        if len(self.items_to_add) > 0:
            self.bulk_add()
            
        self.cur.close()
        self.conn.close()

        print("*"*100)
        print("Work done !!")
        print("*"*100)
