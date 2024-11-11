# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import sys
import mysql.connector
from mysql.connector import Error, InterfaceError

import subprocess

class CrawlMtgPipeline(object):

    def __init__(self):
        self.items_to_update = []
        self.items_to_add = []
        self.items_is_update = 0
        self.items_is_add = 0

        self.NUM_BULK = 5000
        self.MAX_UPDATE = 250
        self.MAX_ADD = 250

        self.conn = None
        self.cur = None

        self.current_page = 1

        self.vendor_fk = ""

        self.prepare_statements()


    def open_spider(self, spider):
        self.connect()


    def connect(self):
        try:
            # self.conn = mysql.connector.connect(
            #     host = "SpiderKing1324.mysql.pythonanywhere-services.com",
            #     user = "SpiderKing1324",
            #     password = "3sGm47Ssa_q@3_X0",
            #     database = "SpiderKing1324$mtg_crawler"
            # )
            self.conn = mysql.connector.connect(
                host = "localhost",
                user = "root",
                password = "",
                database = "mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

        except Exception as e:
            print(f"Error connecting to MySQL: {e}", flush=True)
            self.conn = None


    def reconnect(self):
        try:
            self.conn.ping(reconnect=True, attempts=3, delay=5)
        except mysql.connector.Error as err:
            print(f"Erreur lors de la reconnexion: {err}", flush=True)
            self.connect()


    def prepare_statements(self):
        # Preparing the SELECT statement
        # self.select_query = """
        #     SELECT card_id, card_condition_fk, card_price, card_available
        #     FROM cards
        #     WHERE second_id = %s
        # """
        self.select_query = "SELECT * FROM vendor_cards WHERE vendor_fk = %s AND vendor_card_id = %s"


    def process_item(self, item, spider):
        result = False

        self.vendor_fk = item['vendor_fk']

        if self.conn and self.conn.is_connected():
            try:
                self.cur.execute(self.select_query, (item['vendor_fk'], item["vendor_card_id"]))
                result = self.cur.fetchone()
            except Exception as e:
                spider.logger.error(f"Error processing item: {e}")
                return item
        else:
            spider.logger.error("Connexion à la base de données non établie.")
            self.reconnect()
            try:
                self.cur.execute(self.select_query, (item['vendor_fk'], item["vendor_card_id"]))
                result = self.cur.fetchone()
            except Exception as e:
                spider.logger.error(f"Error processing item: {e}")
                return item

        if self.current_page != item['current_page']:
            self.current_page = item['current_page']

        if result:
            # actual_condition = result[1]
            # actual_price = result[2]
            # actual_available = result[3]

            # if item["card_price"] != actual_price or item["card_available"] != actual_available or item["card_condition_fk"].condition_id != actual_condition:
            self.items_to_update.append([item, result])

            if len(self.items_to_update) >= self.NUM_BULK:
                self.items_is_update += len(self.items_to_update)
                self.bulk_update(spider)

        else:
            self.items_to_add.append(item)

            if len(self.items_to_add) >= self.NUM_BULK:
                self.items_is_add += len(self.items_to_add)
                self.bulk_add(spider)

        return item


    def bulk_update(self, spider):
        if not self.items_to_update:
            return

        try:
            update_query = """
                UPDATE vendor_cards SET card_info = %s WHERE vendor_fk = %s AND vendor_card_id = %s
            """

            for item, result in self.items_to_update:
                card_info = item["card_info"]
                vendor_fk = item['vendor_fk']
                vendor_card_id = item["vendor_card_id"]

                self.reconnect()
                self.cur.execute(update_query, (
                    card_info,
                    vendor_fk,
                    vendor_card_id
                ))

            # if self.items_is_update == self.MAX_UPDATE:
            #     spider.crawler.engine.close_spider(spider, 'Max updates reached')

            self.conn.commit()
            self.items_to_update.clear()

            if self.items_is_update == 5000 or self.items_is_update == 10000 or self.items_is_update == 15000 or self.items_is_update >= 20000:
                print("-"*50, flush=True)
                print(f"UPDATE : GOOD - {self.items_is_update}", flush=True)
                print("-"*50, flush=True)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100, flush=True)
            print(f"Error during bulk update: {e}", flush=True)
            print("*"*100, flush=True)


    def bulk_add(self, spider):
        if not self.items_to_add:
            return

        try:
            add_query = """INSERT INTO vendor_cards (vendor_fk, vendor_card_id, card_info) VALUES (%s,%s,%s)"""


            for item in self.items_to_add:
                vendor_fk = item["vendor_fk"]
                vendor_card_id = item["vendor_card_id"]
                card_info = item["card_info"]

                self.reconnect()
                self.cur.execute(add_query, (
                    vendor_fk,
                    vendor_card_id,
                    card_info,
                ))


            # if self.items_is_add == self.MAX_ADD:
            #     spider.crawler.engine.close_spider(spider, 'Max add reached')

            self.conn.commit()
            self.items_to_add.clear()
            print("-"*50, flush=True)
            print(f"ADD : GOOD - {self.items_is_add}", flush=True)
            print("-"*50, flush=True)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100, flush=True)
            print(f"Error during bulk add: {e}", flush=True)
            print("*"*100, flush=True)


    def close_spider(self, spider):
        if len(self.items_to_update) > 0:
            self.items_is_update += len(self.items_to_update)
            self.bulk_update(spider)
        if len(self.items_to_add) > 0:
            self.items_is_add += len(self.items_to_add)
            self.bulk_add(spider)

        self.cur.close()
        self.conn.close()

        print("*"*100, flush=True)
        print("Work done !!", flush=True)
        print("*"*100, flush=True)

        print("***************!!!!!!!!!!! VENDOR FK")
        print(self.vendor_fk)
        print("***************!!!!!!!!!!! VENDOR FK")
        if self.vendor_fk:
            try:
                print(f"Lancement du script process_data pour le vendor_fk : {self.vendor_fk}", flush=True)
                subprocess.Popen([sys.executable, "crawl_mtg/process_data.py", "process_data", str(self.vendor_fk)])
            except Exception as e:
                print(f"Erreur lors de l'exécution du script process_data: {e}", flush=True)


class CrawlScryfallCardPipeline(object):

    def __init__(self):
        self.connect()
        self.prepare_statements()

    def connect(self):
        try:
            # self.conn = mysql.connector.connect(
            #     host = "SpiderKing1324.mysql.pythonanywhere-services.com",
            #     user = "SpiderKing1324",
            #     password = "3sGm47Ssa_q@3_X0",
            #     database = "SpiderKing1324$mtg_crawler"
            # )
            self.conn = mysql.connector.connect(
                host = "localhost",
                user = "root",
                password = "",
                database = "mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.items_to_add = []
            self.items_is_add = 0
            self.NUM_BULK = 500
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
            SELECT card_info_id
            FROM cards_infos
            WHERE scryfall_id = %s
            AND card_info_name = %s
            AND card_info_collectors_number = %s
        """

    def process_item(self, item, spider):
        try:
            self.reconnect()
            self.cur.execute(self.select_query, (
                item['scryfall_id'],
                item['card_info_name'],
                item['card_info_collectors_number'],
            ))
            result = self.cur.fetchone()
        except Exception as e:
            spider.logger.error(f"Error processing item: {e}")
            return item

        if not result:
            self.items_to_add.append(item)

            if len(self.items_to_add) >= self.NUM_BULK:
                self.items_is_add += len(self.items_to_add)
                self.bulk_add()
        else:
            print(result)

        return item

    def bulk_add(self):
        if not self.items_to_add:
            return

        try:
            add_query = """INSERT INTO cards_infos (scryfall_id, card_info_name, card_info_image, card_info_cost, card_info_text, card_info_power, card_info_toughness, card_info_type, card_info_artist, card_info_collectors_number, card_info_color_fk, card_info_rarity_fk, card_info_set_fk) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

            for item in self.items_to_add:
                scryfall_id = item['scryfall_id']
                card_name = item['card_info_name']
                image = item['card_info_image']
                cmc = item['card_info_cost']
                text = item['card_info_text']
                power = item['card_info_power']
                toughness = item['card_info_toughness']
                type = item['card_info_type']
                artist = item['card_info_artist']
                collector_number = item['card_info_collectors_number']
                color_fk = item['card_info_color_fk'].color_id
                rarity_fk = item['card_info_rarity_fk'].rarity_id
                set_fk = item['card_info_set_fk'].set_id

                self.reconnect()
                self.cur.execute(add_query, (
                    scryfall_id,
                    card_name,
                    image,
                    cmc,
                    text,
                    power,
                    toughness,
                    type,
                    artist,
                    collector_number,
                    color_fk,
                    rarity_fk,
                    set_fk,
                ))


            self.conn.commit()
            self.items_to_add.clear()
            print("-"*50)
            print(f"ADD : GOOD - {self.items_is_add}")
            print("-"*50)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100)
            print(f"Error during bulk add: {e}")
            print("*"*100)

    def close_spider(self, spider):
        if len(self.items_to_add) > 0:
            self.items_is_add += len(self.items_to_add)
            self.bulk_add()

        self.cur.close()
        self.conn.close()

        print("*"*100)
        print("Work done SCRYFALL CARDS !!")
        print("*"*100)


class CrawlScryfallSetPipeline(object):

    def __init__(self):
        self.connect()
        self.prepare_statements()

    def connect(self):
        try:
            # self.conn = mysql.connector.connect(
            #     host = "SpiderKing1324.mysql.pythonanywhere-services.com",
            #     user = "SpiderKing1324",
            #     password = "3sGm47Ssa_q@3_X0",
            #     database = "SpiderKing1324$mtg_crawler"
            # )
            self.conn = mysql.connector.connect(
                host = "localhost",
                user = "root",
                password = "",
                database = "mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.items_to_add = []
            self.items_is_add = 0
            self.NUM_BULK = 500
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
            SELECT set_id
            FROM cards_sets
            WHERE set_abbreviation = %s
            AND set_full_name = %s
        """

    def process_item(self, item, spider):
        try:
            self.reconnect()
            self.cur.execute(self.select_query, (
                item['set_abbreviation'],
                item['set_full_name'],
            ))
            result = self.cur.fetchone()
        except Exception as e:
            spider.logger.error(f"Error processing item: {e}")
            return item

        if not result:
            self.items_to_add.append(item)

            if len(self.items_to_add) >= self.NUM_BULK:
                self.items_is_add += len(self.items_to_add)
                self.bulk_add()
        else:
            print(result)

        return item

    def bulk_add(self):
        if not self.items_to_add:
            return

        try:
            add_query = """INSERT INTO cards_sets (set_abbreviation, set_full_name) VALUES (%s,%s)"""

            for item in self.items_to_add:
                set_abbreviation = item['set_abbreviation']
                set_full_name = item['set_full_name']

                self.reconnect()
                self.cur.execute(add_query, (
                    set_abbreviation,
                    set_full_name,
                ))


            self.conn.commit()
            self.items_to_add.clear()
            print("-"*50)
            print(f"ADD : GOOD - {self.items_is_add}")
            print("-"*50)

        except mysql.connector.Error as e:
            self.conn.rollback()
            print("*"*100)
            print(f"Error during bulk add: {e}")
            print("*"*100)

    def close_spider(self, spider):
        if len(self.items_to_add) > 0:
            self.items_is_add += len(self.items_to_add)
            self.bulk_add()

        self.cur.close()
        self.conn.close()

        print("*"*100)
        print("Work done SCRYFALL SETS !!")
        print("*"*100)
