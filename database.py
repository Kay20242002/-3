import pymysql

class Database:
    def __init__(self):

        self.conn = pymysql.connect(
            host = "localhost",
            user = "root",
            password = "Paro12006!!",
            database = "blacknote"
        )

    def close(self):
        self.conn.close()