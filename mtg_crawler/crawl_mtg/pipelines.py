# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import mysql.connector
from mysql.connector import Error, InterfaceError

class CrawlMtgPipeline(object):

    def __init__(self):
        self.items_to_update = []
        self.items_to_add = []
        self.items_is_update = 0
        self.items_is_add = 0
        self.num_bulk = 1000

        self.conn = None
        self.cur = None

        self.current_page = 1
        #self.connect()
        self.prepare_statements()

    def open_spider(self, spider):
        self.connect()

    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host = "SpiderKing1324.mysql.pythonanywhere-services.com",
                user = "SpiderKing1324",
                password = "3sGm47Ssa_q@3_X0",
                database = "SpiderKing1324$mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.email_for_send_alert = []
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
        self.select_query = """
            SELECT card_id, card_condition_fk, card_price, card_available
            FROM cards
            WHERE second_id = %s
        """


    def process_item(self, item, spider):
        result = False

        if self.conn and self.conn.is_connected():
            try:
                self.cur.execute(self.select_query, (item['second_id'],))
                result = self.cur.fetchone()
            except Exception as e:
                spider.logger.error(f"Error processing item: {e}")
                return item
        else:
            spider.logger.error("Connexion à la base de données non établie.")
            self.reconnect()
            try:
                self.cur.execute(self.select_query, (item['second_id'],))
                result = self.cur.fetchone()
            except Exception as e:
                spider.logger.error(f"Error processing item: {e}")
                return item

        if self.current_page != item['current_page']:
            self.current_page = item['current_page']

        if result:
            actual_condition = result[1]
            actual_price = result[2]
            actual_available = result[3]

            if item["card_price"] != actual_price or item["card_available"] != actual_available or item["card_condition_fk"].condition_id != actual_condition:
                self.items_to_update.append([item, result])

                if len(self.items_to_update) >= self.num_bulk:
                    self.items_is_update += len(self.items_to_update)
                    self.bulk_update(spider)

        else:
            self.items_to_add.append(item)

            if len(self.items_to_add) >= self.num_bulk:
                self.items_is_add += len(self.items_to_add)
                self.bulk_add(spider)

        return item


    def bulk_update(self, spider):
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

            if self.items_is_update == 20000:
                spider.crawler.engine.close_spider(spider, 'Max updates reached')

            self.conn.commit()
            self.items_to_update.clear()

            if self.items_is_update == 5000 or self.items_is_update == 10000 or self.items_is_update == 15000 or self.items_is_update >= 20000:
                print("-"*50, flush=True)
                print(f"UPDATE : GOOD - {self.items_is_update} - {vendor}", flush=True)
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
            add_query = """INSERT INTO cards (second_id, card_foil, card_serialized, card_textured, card_promo, card_prerelease_promo, card_vendor_link, card_available, card_price, card_condition_fk, card_fk, card_langue_fk, card_vendor_fk) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

            vendor = ""

            for item in self.items_to_add:
                second_id = item["second_id"]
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
                    second_id,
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


            if self.items_is_add == 30000:
                spider.crawler.engine.close_spider(spider, 'Max add reached')

            self.conn.commit()
            self.items_to_add.clear()
            print("-"*50, flush=True)
            print(f"ADD : GOOD - {self.items_is_add} - {vendor}", flush=True)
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
        print(f"Last page : {self.current_page}", flush=True)
        print("Work done !!", flush=True)
        print("*"*100, flush=True)


class CrawlScryfallCardPipeline(object):

    def __init__(self):
        self.connect()
        self.prepare_statements()

    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host = "SpiderKing1324.mysql.pythonanywhere-services.com",
                user = "SpiderKing1324",
                password = "3sGm47Ssa_q@3_X0",
                database = "SpiderKing1324$mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.items_to_add = []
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

            if len(self.items_to_add) >= self.num_bulk:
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
            self.conn = mysql.connector.connect(
                host = "SpiderKing1324.mysql.pythonanywhere-services.com",
                user = "SpiderKing1324",
                password = "3sGm47Ssa_q@3_X0",
                database = "SpiderKing1324$mtg_crawler"
            )

            self.cur = self.conn.cursor(buffered=True)

            self.items_to_add = []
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

            if len(self.items_to_add) >= self.num_bulk:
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
