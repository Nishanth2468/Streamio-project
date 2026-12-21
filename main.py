import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
print("TMDB key loaded:", TMDB_API_KEY != "")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"hello" : "mentalist"}

@app.get("/ping")
def ping():
    if TMDB_API_KEY == "":
        print("WARNING: TMDB_API_KEY is not set. Rows will be empty until you add it to .env")

    return {"status" : "ok", "tmdb_key_loaded": TMDB_API_KEY != ""}

@app.get("/manifest.json")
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

@app.get("/catalog/{stremio_type}/{catalog_id}.json")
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
