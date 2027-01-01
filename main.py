import asyncio
from datetime import date
import os
import time

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

load_dotenv()


TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()
if TMDB_API_KEY == "":
    print("WARNING: TMDB_API_KEY is not set. Rows will be empty until you add it to .env")

print("TMDB key loaded:", TMDB_API_KEY != "")

TMDB_API_BASE = "https://image.tmdb.org/t/p/w500"


server = FastAPI()

server.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

def image_url(path):
    if not path:
        return None
    return TMDB_API_BASE + path


def to_meta(film, imdb_id):
    return {
        "id":  imdb_id,
        "type": "movie",
        "name": film.get("title") or film.get("original_title"),
        "poster": image_url(film.get("poster_path")),
        "description": film.get("overview", ""),
        "releaseInfo": (film.get("relese_date")or "")[:4],
    }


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


async def fetch_imdb_id(client, tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/external_ids"
    try:
        response = await client.get(url, params={"api_key": TMDB_API_KEY})
        response.raise_for_status()
    except httpx.HTTPError as error:
        print("external_ids failed for", tmdb_id, ":", error)
        return None
    return response.json().get("imdb_id")


@server.get("/debug/tmdb")
async def debug_tmdb():
    try:
        films = await fetch_latest_telugu()
    except httpx.HTTPError as error:
        print("TMDB call failed:", error)
        return {"ok": False, "films": []}
    
    titles = []
    for film in films:
        titles.append(film.get("release_date", "?") + "|" + film["title"])
    return {"ok": True, "count": len(titles), "films": titles}

@server.get("/debug/metas")
async def debug_metas():
    try:
        films = await fetch_latest_telugu()
    except httpx.HTTPError as error:
        print("TMDB call failed:", error)
        return {"ok": False, "metas": []}

    start = time.perf_counter()
    imdb_ids = []
    async with httpx.AsyncClient(timeout=10) as client:
        # for film in films:
        #     imdb_id = await fetch_imdb_id(client, film["id"])
        #     imdb_ids.append(imdb_id)
        tasks = []
        for film in films:
            tasks.append(fetch_imdb_id(client, film["id"]))
        imdb_ids = await asyncio.gather(*tasks)
    seconds = time.perf_counter() - start

    metas = []
    for film, imdb_id in zip(films, imdb_ids):
        if not imdb_id:
            continue
        if not film.get("poster_path"):
            continue
        metas.append(to_meta(film, imdb_id))

    return {
        "ok": True,
        "tmdb_count": len(films),
        "kept": len(metas),
        "lookup_seconds": round(seconds, 2),
        "metas": metas,
    }


@server.get("/")
def home():
    return {"hello" : "mentalist"}

@server.get("/ping")
def ping():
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
