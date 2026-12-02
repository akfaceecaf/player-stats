from dataclasses import dataclass

import inflection


@dataclass
class AveragesStatSet:
    playerId: int
    seasonId: str
    teamId: int
    teamAbv: str
    gp: int
    pts: float
    reb: float
    ast: float
    stl: float
    blk: float
    fgPct: float
    fg3Pct: float
    ftPct: float

    @classmethod
    def from_api_res(cls, res):
        return cls(
            res["PLAYER_ID"],
            res["SEASON_ID"],
            res["TEAM_ID"],
            res["TEAM_ABBREVIATION"],
            res["GP"],
            res["PTS"],
            res["REB"],
            res["AST"],
            res["STL"],
            res["BLK"],
            res["FG_PCT"],
            res["FG3_PCT"],
            res["FT_PCT"],
        )

    @classmethod
    def from_db_res(cls, res):
        return cls(
            res["player_id"],
            res["season_id"],
            res["team_id"],
            res["team_abv"],
            res["gp"],
            res["pts"],
            res["reb"],
            res["ast"],
            res["stl"],
            res["blk"],
            res["fg_pct"],
            res["fg3_pct"],
            res["ft_pct"],
        )

    def to_json(self):
        return {
            "playerId": self.playerId,
            "seasonId": self.seasonId,
            "teamId": self.teamId,
            "teamAbv": self.teamAbv,
            "gp": self.gp,
            "pts": self.pts,
            "reb": self.reb,
            "ast": self.ast,
            "stl": self.stl,
            "blk": self.blk,
            "fgPct": self.fgPct,
            "fg3Pct": self.fg3Pct,
            "ftPct": self.ftPct,
        }

    def to_db_json(self):
        return {inflection.underscore(k): v for k, v in self.to_json().items()}
