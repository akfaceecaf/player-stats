from sqlalchemy import Column, Float, Integer, MetaData, String, Table, create_engine
from sqlalchemy.dialects.postgresql import insert

from .db_schemas import TABLE_COLS
from .player_db import PlayerDB

PY_SQL_DTYPE_MAP = {"int64": Integer, "str": String, "float": Float}


class PostgresDB(PlayerDB):
    def __init__(self, db_url, schemas):
        self.db_url = db_url
        self.schemas = schemas
        # connect to server
        self.engine = create_engine(self.db_url)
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
        if len(data) > 0:
            with self.__connect() as conn:
                stmt = insert(tb)
                # upsert latest data if primary key exists
                excluded_set = {
                    k.name: stmt.excluded[k.name]
                    for k in tb.columns
                    if not k.primary_key
                }
                update_stmt = stmt.on_conflict_do_update(
                    constraint=tb.primary_key, set_=excluded_set
                )
                conn.execute(update_stmt, data)
