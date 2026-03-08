from werkzeug.security import check_password_hash


class UserRepository:
    def __init__(self, db_factory):
        self.db_factory = db_factory

    @property
    def db(self):
        return self.db_factory()

    def find_by_email(self, email: str):
        return self.db.users.find_one({"email": email}, {"_id": 0})

    def verify_password(self, email: str, password: str):
        user = self.find_by_email(email)
        return user if user and check_password_hash(user.get("password_hash", ""), password) else None

    def upsert(self, doc: dict):
        self.db.users.update_one({"email": doc["email"]}, {"$set": doc}, upsert=True)
