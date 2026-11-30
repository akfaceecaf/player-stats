TABLE_GROUPS = {
    "stats": ["PerGameSeasonTotalsRegularSeason", "PerGameSeasonTotalsPostSeason"],
}

DB_SCHEMAS = {
    "metadata": {
        "cols": [
            {"name": "playerId", "dtype": "int64"},
            {"name": "fullName", "dtype": "str"},
            {"name": "position", "dtype": "str"},
            {"name": "height", "dtype": "str"},
            {"name": "weight", "dtype": "str"},
            {"name": "birthDate", "dtype": "str"},
            {"name": "country", "dtype": "str"},
            {"name": "teamId", "dtype": "int64"},
            {"name": "teamName", "dtype": "str"},
        ]
    },
    "PerGameSeasonTotalsRegularSeason": {
        "cols": [
            {"name": "playerId", "dtype": "int64"},
            {"name": "seasonId", "dtype": "str"},
            {"name": "teamId", "dtype": "int64"},
            {"name": "teamAbv", "dtype": "str"},
            {"name": "gp", "dtype": "int64"},
            {"name": "pts", "dtype": "float"},
            {"name": "reb", "dtype": "float"},
            {"name": "ast", "dtype": "float"},
            {"name": "stl", "dtype": "float"},
            {"name": "blk", "dtype": "float"},
            {"name": "fgPct", "dtype": "float"},
            {"name": "fg3Pct", "dtype": "float"},
            {"name": "ftPct", "dtype": "float"},
        ]
    },
    "PerGameSeasonTotalsPostSeason": {
        "cols": [
            {"name": "playerId", "dtype": "int64"},
            {"name": "seasonId", "dtype": "str"},
            {"name": "teamId", "dtype": "int64"},
            {"name": "teamAbv", "dtype": "str"},
            {"name": "gp", "dtype": "int64"},
            {"name": "pts", "dtype": "float"},
            {"name": "reb", "dtype": "float"},
            {"name": "ast", "dtype": "float"},
            {"name": "stl", "dtype": "float"},
            {"name": "blk", "dtype": "float"},
            {"name": "fgPct", "dtype": "float"},
            {"name": "fg3Pct", "dtype": "float"},
            {"name": "ftPct", "dtype": "float"},
        ]
    },
}
