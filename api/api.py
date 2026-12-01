from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.classes.exceptions import NBADataError
from src.classes.player import Player
from src.classes.player_repository import PlayerRepository
from src.player import get_image_url, get_players
from src.utils import connect_db

app = FastAPI()


player_repo = PlayerRepository(connect_db())


@app.get("/")
def index():
    return {"status": "ok"}


@app.exception_handler(NBADataError)
def nba_data_exception_handler(req, exc: NBADataError):
    return JSONResponse(
        {"message": f"Could not fetch NBA data: {exc.message}"}, exc.status_code
    )


# fetch list of players
@app.get("/players")
def players():
    raw_players = get_players()
    players = [Player.from_api_resp(p).to_json() for p in raw_players]
    return players


@app.get("/stats/{player_id}")
def stats(player_id):
    metadata = player_repo.fetch_metadata(int(player_id)).to_json()
    stats = {
        k: [s.to_json() for s in v]
        for k, v in player_repo.fetch_stats(int(player_id), "PerGame").items()
    }
    image_url = get_image_url(player_id)
    return {
        "metadata": metadata,
        "stats": stats,
        "imageUrl": image_url,
    }
