from datetime import datetime, timedelta, timezone
from pymongo import ASCENDING, DESCENDING, MongoClient


class MongoExtension:
    def __init__(self) -> None:
        self.client = None
        self.db = None

    def init_app(self, app) -> None:
        uri = app.config["MONGO_URI"]
        self.client = MongoClient(uri)
        self.db = self.client.get_default_database()

    def ensure_indexes(self) -> None:
        now_plus = int(timedelta(days=14).total_seconds())
        self.db.users.create_index("email", unique=True)
        self.db.metric_snapshots.create_index([("store_id", ASCENDING), ("timestamp", DESCENDING)])
        self.db.observations.create_index([("store_id", ASCENDING), ("timestamp", DESCENDING)])
        self.db.observations.create_index("expires_at", expireAfterSeconds=0)
        self.db.metric_snapshots.create_index("expires_at", expireAfterSeconds=0)
        self.db.zones.create_index([("store_id", ASCENDING), ("zone_id", ASCENDING)], unique=True)

    @staticmethod
    def ttl_expiry(days: int = 14):
        return datetime.now(timezone.utc) + timedelta(days=days)


mongo = MongoExtension()
