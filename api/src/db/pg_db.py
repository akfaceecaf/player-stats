from sqlalchemy import (
    Column,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    insert,
)

from .db_schemas import TABLE_COLS
from .player_db import PlayerDB

PY_SQL_DTYPE_MAP = {"int64": Integer, "str": String, "float": Float}


class PostgresDB(PlayerDB):
    def __init__(self, dialect, driver, user, host, db_name, schemas):
        self.dialect = dialect
        self.driver = driver
        self.user = user
        self.host = host
        self.db_name = db_name
        self.schemas = schemas
        # connect to server
        self.engine = create_engine(
            f"{self.dialect}+{self.driver}://{self.user}@{self.host}/{self.db_name}"
        )
        # build tables
        self.metadata_obj = MetaData()
        for tb, args in self.schemas.items():
            cols = [self._build_col(**c) for c in TABLE_COLS[args["cols"]]]
            Table(tb, self.metadata_obj, *cols)
        self.metadata_obj.create_all(self.engine)

    def __connect(self):
        return self.engine.begin()

    def _build_col(self, name, dtype, kwargs=None):
        return Column(name, PY_SQL_DTYPE_MAP[dtype], **(kwargs or {}))

    def _get_table(self, table):
        tb = self.metadata_obj.tables.get(table)
        if tb is None:
            raise KeyError("table does not exist")
        return tb

    def query(self, player_id, table):
        tb = self._get_table(table)
        with self.__connect() as conn:
            res = conn.execute(tb.select().where(tb.c.player_id == player_id))
        return res.mappings().all()

    def write(self, data, table):
        tb = self._get_table(table)
        insert_stmt = insert(tb)
        if len(data) > 0:
            with self.__connect() as conn:
                conn.execute(insert_stmt, data)
