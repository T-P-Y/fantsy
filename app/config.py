import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
PROXY_URL = os.getenv("PROXY_URL")

DB_USER = os.getenv("DB_USER", "rpg_user")
DB_PASS = os.getenv("DB_PASS", "rpg_secret_pass")
DB_NAME = os.getenv("DB_NAME", "dark_fantasy_db")
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")

DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
