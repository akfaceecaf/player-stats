from dataclasses import dataclass

import inflection


@dataclass
class Metadata:
    playerId: int
    fullName: str
    position: str
    height: str
    weight: str
    birthDate: str
    country: str
    teamId: int
    teamName: str

    @classmethod
    def from_api_res(cls, res):
        return cls(
            res["PERSON_ID"],
            res["DISPLAY_FIRST_LAST"],
            res["POSITION"],
            res["HEIGHT"],
            res["WEIGHT"],
            res["BIRTHDATE"],
            res["COUNTRY"],
            res["TEAM_ID"],
            res["TEAM_NAME"],
        )

    @classmethod
    def from_db_res(cls, res):
        return cls(
            res["player_id"],
            res["full_name"],
            res["position"],
            res["height"],
            res["weight"],
            res["birth_date"],
            res["country"],
            res["team_id"],
            res["team_name"],
        )

    def to_json(self):
        return {
            "playerId": self.playerId,
            "fullName": self.fullName,
            "position": self.position,
            "height": self.height,
            "weight": self.weight,
            "birthDate": self.birthDate,
            "country": self.country,
            "teamId": self.teamId,
            "teamName": self.teamName,
        }

    def to_db_json(self):
        return {inflection.underscore(k): v for k, v in self.to_json().items()}
