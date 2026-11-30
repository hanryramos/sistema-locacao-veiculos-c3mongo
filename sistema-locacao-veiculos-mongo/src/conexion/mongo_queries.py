from pathlib import Path
import pymongo


class MongoQueries:
    def __init__(self, auth: bool = False):
        self.host = "localhost"
        self.port = 27017
        self.service_name = "labdatabase"
        self.auth = auth
        self.mongo_client = None
        self.db = None

        auth_file = (
            Path(__file__).resolve().parent
            / "passphrase"
            / "authentication.mongo"
        )
        if auth_file.exists():
            conteudo = auth_file.read_text(encoding="utf-8").strip()
            if "," in conteudo:
                self.user, self.passwd = (
                    parte.strip() for parte in conteudo.split(",", 1)
                )
            else:
                self.user, self.passwd = "", ""
        else:
            self.user, self.passwd = "", ""

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def connect(self):
        if self.auth and self.user and self.passwd:
            uri = f"mongodb://{self.user}:{self.passwd}@{self.host}:{self.port}/"
        else:
            uri = f"mongodb://{self.host}:{self.port}/"

        self.mongo_client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.mongo_client[self.service_name]
        return self.db

    def close(self):
        if self.mongo_client is not None:
            self.mongo_client.close()
            self.mongo_client = None
            self.db = None
