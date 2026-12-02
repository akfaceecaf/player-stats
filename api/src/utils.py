import os

from dotenv import load_dotenv

from .configs import DB_PATH
from .db.db_schemas import DB_SCHEMAS
from .db.disk_db import DiskDB
from .db.pg_db import PostgresDB

load_dotenv()


DB_URL = os.getenv("DATABASE_URL")


def connect_db():
    # return DiskDB(DB_PATH, DB_SCHEMAS)  # disk_db
    return PostgresDB(DB_URL, DB_SCHEMAS)
