from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"Hello" : "Mentalist"}

@app.get("/ping")
def ping():
    return {"Status" : "ok"}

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