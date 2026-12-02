import os

import numpy as np
import pandas as pd

from .db_schemas import TABLE_COLS
from .player_db import PlayerDB


class DiskDB(PlayerDB):
    def __init__(self, db_dir, schemas: dict):
        self.db_dir = db_dir
        self.data = {}
        self.schemas = schemas

        # load all tables
        for name, args in self.schemas.items():
            cols = TABLE_COLS[args["cols"]]
            if not os.path.isfile(self.db_dir / f"{name}.csv"):
                print(f"New table dataframe created at: {self.db_dir / f'{name}.csv'}")
                pd.DataFrame(columns=[c["name"] for c in cols]).to_csv(
                    self.db_dir / f"{name}.csv", index=False
                )
            self.data[name] = pd.read_csv(
                self.db_dir / f"{name}.csv", dtype={c["name"]: c["dtype"] for c in cols}
            )

    def check_tb_exists(self, table):
        if table not in self.data:
            raise KeyError("Invalid table name")

    def _conv_to_json(self, df):
        return df.replace({np.nan: None}).to_dict(orient="records")

    def query(self, player_id, table):
        self.check_tb_exists(table)
        tb = self.data[table]
        return self._conv_to_json(tb.loc[tb["player_id"] == player_id])

    # list of json
    def write(self, data, table: str):
        self.check_tb_exists(table)
        df_data = pd.DataFrame(data).reindex(columns=self.data[table].columns)

        df_data.to_csv(
            self.db_dir / f"{table}.csv", index=False, mode="a", header=False
        )
        self.data[table] = pd.concat([self.data[table], df_data], ignore_index=True)
