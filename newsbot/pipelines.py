import psycopg2

class PostgresPipeline:
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host=crawler.settings.get("POSTGRES_HOST"),
            db=crawler.settings.get("POSTGRES_DB"),
            user=crawler.settings.get("POSTGRES_USER"),
            password=crawler.settings.get("POSTGRES_PASSWORD"),
            port=crawler.settings.getint("POSTGRES_PORT", 5432),
        )

    def __init__(self, host, db, user, password, port):
        self.host = host
        self.db = db
        self.user = user
        self.password = password
        self.port = port
        self.conn = None
        self.cur = None

    def open_spider(self, spider):
        print("CONECTANDO NO POSTGRES...")

        self.conn = psycopg2.connect(
            host=self.host,
            dbname=self.db,
            user=self.user,
            password=self.password,
            port=self.port,
            
        )
        self.cur = self.conn.cursor()

    def close_spider(self, spider):
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()

    def process_item(self, item, spider):
        print("pipeline rodou:", item.get("title"))
        
        self.cur.execute(
            """
            INSERT INTO articles (url, title, author, text)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING
            """,
            (item["url"], item["title"], item["author"], item["text"]),
            
        )
        self.conn.commit()
        return item
