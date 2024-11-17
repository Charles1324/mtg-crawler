import mysql.connector
from contextlib import contextmanager


CARD_TO_UPDATE = []
CARD_TO_ADD = []
DB_CONFIG = {
    "host": "SpiderKing1324.mysql.pythonanywhere-services.com",
    "user": "SpiderKing1324",
    "password": "3sGm47Ssa_q@3_X0",
    "database": "SpiderKing1324$mtg_crawler"
}


@contextmanager
def connection():
    conn = None
    cur = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor(buffered=True)
        yield cur, conn
    except Exception as e:
        print(f"(connection() - data_pipeline.py) Error connecting to MySQL: {e}", flush=True)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def disconnect(cur, conn):
    cur.close()
    conn.close()


def data_pipeline(cards):
    # Preparing the SELECT statement
    select_query = """
        SELECT card_id, card_condition_fk, card_price, card_available
        FROM cards
        WHERE second_id = %s
    """

    try:
        with connection() as (cur, conn):
            for card in cards:
                if card["second_id"]:
                    cur.execute(select_query, (card["second_id"],))

                result = cur.fetchone()

                if result:
                    actual_condition = result[1]
                    actual_price = result[2]
                    actual_available = result[3]

                    if card["card_price"] != actual_price or card["card_available"] != actual_available or card["card_condition_fk"] != actual_condition:
                        CARD_TO_UPDATE.append([card, result])

                else:
                    CARD_TO_ADD.append(card)

        disconnect(cur, conn)
        bulk_update()
        bulk_add()

    except Exception as e:
        print(f"(data_pipeline(cards) - data_pipeline.py) ERROR IN DATA PIPELINE: {e}", flush=True)


def bulk_update():
    if not CARD_TO_UPDATE:
        return

    try:
        update_query = """
            UPDATE cards SET card_price = %s, card_available = %s, card_condition_fk = %s, card_vendor_link = %s WHERE card_id = %s
        """

        with connection() as (cur, conn):

            for item, result in CARD_TO_UPDATE:
                new_price = item["card_price"]
                is_available = item["card_available"]
                condition_id = item["card_condition_fk"]
                card_vendor_link = item["card_vendor_link"]
                card_id = result[0]

                cur.execute(update_query, (
                    new_price,
                    is_available,
                    condition_id,
                    card_vendor_link,
                    card_id
                ))

            conn.commit()
            CARD_TO_UPDATE.clear()

    except mysql.connector.Error as e:
        print("*"*100, flush=True)
        print(f"(bulk_update() - data_pipeline.py) Error during bulk update: {e}", flush=True)
        print("*"*100, flush=True)


def bulk_add():
    if not CARD_TO_ADD:
        return

    try:
        add_query = """INSERT INTO cards (second_id, card_foil, card_serialized, card_textured, card_promo, card_prerelease_promo, card_vendor_link, card_available, card_price, card_condition_fk, card_fk, card_langue_fk, card_vendor_fk) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

        with connection() as (cur, conn):

            for item in CARD_TO_ADD:
                second_id = item["second_id"]
                is_foil = item["card_foil"]
                card_serialized = item["card_serialized"]
                card_textured = item["card_textured"]
                card_promo = item["card_promo"]
                card_prerelease_promo = item["card_prerelease_promo"]
                card_vendor_link = item["card_vendor_link"]
                is_available = item["card_available"]
                price = item["card_price"]
                condition_id = item["card_condition_fk"]
                card_fk = item["card_fk"]
                card_langue_fk= item["card_langue_fk"]
                card_vendor_fk = item["card_vendor_fk"]

                cur.execute(add_query, (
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

            conn.commit()
            CARD_TO_ADD.clear()

    except mysql.connector.Error as e:
        print("*"*100, flush=True)
        print(f"(bulk_add() - data_pipeline.py) Error during bulk add: {e}", flush=True)
        print("*"*100, flush=True)