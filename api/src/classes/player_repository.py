from ..db.db_schemas import DB_SCHEMAS
from .exceptions import PlayerNotFoundError
from .metadata import Metadata
from .stat_sets import AveragesStatSet


class PlayerRepository:
    def __init__(self, storage):
        self.storage = storage

    def fetch_metadata(self, player_id):
        res = self.storage.query(player_id, "metadata")
        if len(res) == 0:
            raise PlayerNotFoundError()
        return Metadata(**res[0])

    def fetch_stats(self, player_id, per_mode):
        res = {}
        for tb in [k for k, v in DB_SCHEMAS.items() if v.get("per_mode") == per_mode]:
            data = [AveragesStatSet(**r) for r in self.storage.query(player_id, tb)]
            res[tb] = data
        return res
