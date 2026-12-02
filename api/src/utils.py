import os

from dotenv import load_dotenv

from .configs import DB_PATH
from .db.db_schemas import DB_SCHEMAS
from .db.disk_db import DiskDB
from .db.pg_db import PostgresDB

load_dotenv()


PG_DB_DIALECT = os.getenv("PG_DB_DIALECT")
PG_DB_DRIVER = os.getenv("PG_DB_DRIVER")
PG_DB_USER = os.getenv("PG_DB_USER")
PG_DB_HOST = os.getenv("PG_DB_HOST")
PG_DB_NAME = os.getenv("PG_DB_NAME")


def connect_db():
    # return DiskDB(DB_PATH, DB_SCHEMAS) # disk_db
    return PostgresDB(
        PG_DB_DIALECT, PG_DB_DRIVER, PG_DB_USER, PG_DB_HOST, PG_DB_NAME, DB_SCHEMAS
    )
