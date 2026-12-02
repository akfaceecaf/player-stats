TABLE_COLS = {
    "metadata": [
        {
            "name": "player_id",
            "dtype": "int64",
            "kwargs": {"primary_key": True, "autoincrement": False},
        },
        {"name": "full_name", "dtype": "str"},
        {"name": "position", "dtype": "str"},
        {"name": "height", "dtype": "str"},
        {"name": "weight", "dtype": "str"},
        {"name": "birth_date", "dtype": "str"},
        {"name": "country", "dtype": "str"},
        {"name": "team_id", "dtype": "int64"},
        {"name": "team_name", "dtype": "str"},
    ],
    "stats": [
        {
            "name": "player_id",
            "dtype": "int64",
            "kwargs": {"primary_key": True, "autoincrement": False},
        },
        {
            "name": "season_id",
            "dtype": "str",
            "kwargs": {"primary_key": True, "autoincrement": False},
        },
        {
            "name": "team_id",
            "dtype": "int64",
            "kwargs": {"primary_key": True, "autoincrement": False},
        },
        {"name": "team_abv", "dtype": "str"},
        {"name": "gp", "dtype": "int64"},
        {"name": "pts", "dtype": "float"},
        {"name": "reb", "dtype": "float"},
        {"name": "ast", "dtype": "float"},
        {"name": "stl", "dtype": "float"},
        {"name": "blk", "dtype": "float"},
        {"name": "fg_pct", "dtype": "float"},
        {"name": "fg3_pct", "dtype": "float"},
        {"name": "ft_pct", "dtype": "float"},
    ],
}


DB_SCHEMAS = {
    "metadata": {"cols": "metadata"},
    "per_game_season_totals_regular_season": {
        "cols": "stats",
        "per_mode": "PerGame",
        "dataset": "SeasonTotalsRegularSeason",
    },
    "per_game_season_totals_post_season": {
        "cols": "stats",
        "per_mode": "PerGame",
        "dataset": "SeasonTotalsPostSeason",
    },
}
