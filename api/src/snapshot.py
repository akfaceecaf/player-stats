import logging
import time
from functools import partial
from pathlib import Path

from .classes.metadata import Metadata
from .classes.stat_sets import AveragesStatSet
from .db.db_schemas import DB_SCHEMAS
from .player import get_metadata, get_players
from .stats import get_player_stats
from .utils import connect_db

# logging
logger = logging.getLogger("snapshot")
logging.basicConfig(
    format="%(asctime)s %(name)s: %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %I:%M:%S %p",
    filename=(Path(__file__).parent.parent / "logs" / "snapshot.log").absolute(),
    encoding="utf-8",
    level=logging.DEBUG,
)

stats_table_lookup = {
    (v["per_mode"], v["dataset"]): k
    for k, v in DB_SCHEMAS.items()
    if v["cols"] == "stats"
}


def metadata_fn(player_id):
    raw_metadata = get_metadata(player_id)
    metadata = Metadata.from_api_res(
        raw_metadata,
    )
    return [("metadata", [metadata.to_json()])]


def stats_fn(player_id, per_mode):
    raw_stats = get_player_stats(player_id, per_mode)
    # table name is {PER_MODE}{DATASET}
    stats = [
        (
            stats_table_lookup[(per_mode, k)],
            [AveragesStatSet.from_api_res(s).to_json() for s in v],
        )
        for k, v in raw_stats.items()
    ]
    return stats


RUNS = [
    {"fn": metadata_fn, "tables": ["metadata"]},
    {
        "fn": partial(stats_fn, per_mode="PerGame"),
        "tables": [
            tb for tb, v in DB_SCHEMAS.items() if v.get("per_mode") == "PerGame"
        ],
    },
]


def main():
    db = connect_db()
    players = get_players()
    logger.info(f"Players: {len(players)}")

    for player in players:
        time.sleep(1)
        player_id = player["id"]

        # runs are functions which return list of table, data
        for run in RUNS:
            try:
                # perform run only if player needs to be updated (e.g new player)
                if any(len(db.query(player_id, tb)) > 0 for tb in run["tables"]):
                    continue

                data = run["fn"](player_id)
                for tb, rows in data:
                    db.write(rows, tb)
            except Exception:
                logger.exception(f"Error fetching for player: {player_id}")


if __name__ == "__main__":
    main()
