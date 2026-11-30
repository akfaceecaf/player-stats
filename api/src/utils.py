from src.configs import DB_PATH
from src.db.db_schemas import DB_SCHEMAS
from src.db.disk_db import DiskDB


def connect_db():
    return DiskDB(DB_PATH, DB_SCHEMAS)
