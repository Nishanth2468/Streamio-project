from datetime import date
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

load_dotenv()


TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").split()
if TMDB_API_KEY == "":
    print("WARNING: TMDB_API_KEY is not set. Rows will be empty until you add it to .env")

print("TMDB key loaded:", TMDB_API_KEY != "")


server = FastAPI()

server.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

async def fetch_latest_telugu():
    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "with_original_language": "te",
        "sort_by": "primary_release_date.desc",
        "primary_release_date.lte": date.today().isoformat(),
        "include_adult": "false",
        "page": 1,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    return data["results"]


@server.get("/debug/tmdb")
async def debug_tmdb():
    try:
        films = await fetch_latest_telugu()
    except httpx.HTTPError as error:
        print("TMDB calll failed:", error)
        return {"ok": False, "films": []}
    
    titles = []
    for film in films:
        titles.append(film["release_date"] + "|" + film["title"])
    return {"ok": True, "count": len(titles), "films": titles}


@server.get("/")
def home():
    return {"hello" : "mentalist"}

@server.get("/ping")
def ping():
    # if TMDB_API_KEY == "":
    #     print("WARNING: TMDB_API_KEY is not set. Rows will be empty until you add it to .env")

    return {"status" : "ok", "tmdb_key_loaded": TMDB_API_KEY != ""}

@server.get("/manifest.json")
def manifest():
    return {
        "id": "com.mentalist.stremio",
        "version": "0.0.1",
        "name": "Mentalist Indian Catalog",
        "description": "Latest Indian movies and series",
        "resources": ["catalog"],
        "types": ["movie", "series"],
        "idPrefixes": ["tt"],
        "catalogs": [
            {
                "type": "movie",
                "id": "latest_telugu_movie",
                "name": "Latest Telugu - Movie",
            }
        ],
    }

@server.get("/catalog/{stremio_type}/{catalog_id}.json")
def catalog(stremio_type: str, catalog_id: str):
    if catalog_id != "latest_telugu_movie":
        return {"metas": []}
    
    return {
        "metas": [
            {
                "id": "tt8178634",
                "type": "movie",
                "name": "RRR",
                "poster": "https://images.metahub.space/poster/medium/tt8178634/img",
            },
            {
                "id": "tt2631186",
                "type": "movie",
                "name": "Baahubali: The Beginning",
                "poster": "https://images.metahub.space/poster/medium/tt2631186/img",
            },
            {
                "id": "tt9389998",
                "type": "movie",
                "name": "Pushpa: The Rise",
                "poster": "https://images.metahub.space/poster/medium/tt9389998/img",
            },
        ]
    }
