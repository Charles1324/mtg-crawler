# import mysql.connector

# try:
#     conn = mysql.connector.connect(
#         host = "localhost",
#         user = "root",
#         database = "mtg_crawler"
#     )

#     cur = conn.cursor(buffered=True)
# except Exception as e:
#     print(f"Error connecting to MySQL: {e}")

# select_query = """SELECT card_fk, card_vendor_fk, card_langue_fk, card_foil, card_serialized, card_textured, card_promo, card_prerelease_promo, card_id FROM cards WHERE second_id Is Null;"""
# update_query = """UPDATE cards SET second_id = %s WHERE card_id = %s"""

# all_second_id = []
# total_update = 0

# try:
#     cur.execute(select_query)
#     cards = cur.fetchall()
# except:
#     print("!"*100)
#     print("Une erreur est survenur lors de la RÉCUPÉRATION des cards!!!")
#     print("!"*100)

# for card in cards:
#     card_info_fk = card[0]
#     vendor_fk = card[1]
#     language_fk = card[2]
#     is_foil = card[3]
#     is_serial = card[4]
#     is_textured = card[5]
#     is_promo = card[6]
#     is_pre_promo = card[7]

#     second_id = f"{card_info_fk}-{vendor_fk}-{language_fk}-{1 if is_foil else 0}-{1 if is_serial else 0}-{1 if is_textured else 0}-{1 if is_promo else 0}-{1 if is_pre_promo else 0}"
    
#     all_second_id.append([second_id, card[8]])

#     if len(all_second_id) >= 1000:
#         try:
#             for second_id, card_id in all_second_id:
#                 cur.execute(update_query, (second_id, card_id))

#             conn.commit()
#             total_update += len(all_second_id)
#             all_second_id.clear()

#             print("*"*50)
#             print(total_update)
#             print("*"*50)
#         except:
#             print("!"*100)
#             print("Une erreur est survenur lors de la CRÉATION des second_id!!!")
#             print("!"*100)

# if len(all_second_id) > 0:
#     try:
#         for second_id, card_id in all_second_id:
#             cur.execute(update_query, (second_id, card_id))

#         conn.commit()
#         total_update += len(all_second_id)
#         all_second_id.clear()

#         print("-"*50)
#         print(total_update)
#         print("-"*50)
#     except:
#         print("!"*100)
#         print("Une erreur est survenur lors de la CRÉATION des second_id!!!")
#         print("!"*100)


# print("*"*50)
# print("FINI")
# print("*"*50)

# cur.close()
# conn.close()

import requests

proxies = [
    'http://35.185.196.38:3128',
    'http://47.88.31.196:8080',
    'http://109.123.80.30:9480',
    'http://164.92.207.53:3128',
]

def check_proxy(proxy):
    try:
        response = requests.get('http://httpbin.org/ip', proxies={"http": proxy, "https": proxy}, timeout=5)
        if response.status_code == 200:
            print(f"Proxy {proxy} is working")
            return True
    except:
        print(f"Proxy {proxy} failed")
    return False

working_proxies = [proxy for proxy in proxies if check_proxy(proxy)]

print("Working proxies:", working_proxies)