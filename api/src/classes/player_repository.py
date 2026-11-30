from ..db.db_schemas import TABLE_GROUPS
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

    def fetch_stats(self, player_id):
        res = {}
        for tb in TABLE_GROUPS["stats"]:
            data = [AveragesStatSet(**r) for r in self.storage.query(player_id, tb)]
            res[tb] = data
        return res
