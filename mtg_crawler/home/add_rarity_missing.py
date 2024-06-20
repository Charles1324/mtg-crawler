import mysql.connector


conn = mysql.connector.connect(
            host = "SpiderKing1324.mysql.pythonanywhere-services.com",
            user = "SpiderKing1324",
            password = "3sGm47Ssa_q@3_X0",
            database = "SpiderKing1324$mtg_crawler"
        )

cur = conn.cursor()


cur.execute(""" UPDATE cards_infos SET card_info_rarity_fk = 1 WHERE card_info_rarity_fk IS Null""")
conn.commit()