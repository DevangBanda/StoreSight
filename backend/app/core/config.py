from functools import lru_cache
from os import getenv


class Settings:
    env: str = getenv("SHOPALYTICS_ENV", "development")
    secret_key: str = getenv("SHOPALYTICS_SECRET_KEY", "dev-secret")
    jwt_secret: str = getenv("SHOPALYTICS_JWT_SECRET", "dev-jwt-secret")
    mongo_uri: str = getenv("MONGO_URI", "mongodb://localhost:27017/shopalytics")
    redis_url: str = getenv("REDIS_URL", "redis://localhost:6379/0")
    socketio_channel: str = getenv("SOCKETIO_CHANNEL", "shopalytics")
    cors_origins = [item.strip() for item in getenv("CORS_ORIGINS", "*").split(",")]

    def as_flask_config(self) -> dict:
        return {
            "SECRET_KEY": self.secret_key,
            "JWT_SECRET_KEY": self.jwt_secret,
            "MONGO_URI": self.mongo_uri,
            "ENV": self.env,
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
