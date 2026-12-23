import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

_database_url = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:@localhost/bint_cham?charset=utf8mb4",
)
if _database_url.startswith("postgres://"):
    _database_url = "postgresql+psycopg://" + _database_url[len("postgres://"):]
elif _database_url.startswith("postgresql://"):
    _database_url = "postgresql+psycopg://" + _database_url[len("postgresql://"):]


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    UPLOAD_FOLDER = Path(__file__).parent / "static" / "uploads"
    STORE_WHATSAPP = "".join(
        character
        for character in os.getenv("STORE_WHATSAPP", "22248444441")
        if character.isdigit()
    )
    STORE_ADDRESS = "42H4+7VG, Nouakchott, Mauritania"
    STORE_MAPS_URL = "https://maps.app.goo.gl/udbJBSNzYWHsMY6MA"
    STORE_MAP_EMBED_URL = (
        "https://www.google.com/maps?q=18.1281999,-15.9927943&z=16&output=embed"
    )
    STORE_MAP_RATING = "4.1"
    STORE_MAP_REVIEW_COUNT = 29
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    REMEMBER_COOKIE_HTTPONLY = True
