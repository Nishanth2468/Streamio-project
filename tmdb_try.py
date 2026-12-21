import os

import httpx
from dotenv import load_dotenv

load_dotenv()
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()

url = "https://api.themoviedb.org/3/discover/movie"
params = {
    "api_key": TMDB_API_KEY,
    "with_original_language": "te",
    "sort_by": "primary_release_date.desc",
    "primary_release_date.lte": "2026-12-21",
    "include_adult": "false",
    "page": 1,
}

# response = httpx.get(url, params=params, timeout=10)

# print("Status code:", response.status_code)
# # print("Key length:", len(TMDB_API_KEY))
# # print("Last char:", repr(TMDB_API_KEY[-1]))
# # print("TMDB says:", response.text)

# data = response.json()
# print("Total results:", data["total_results"])

# for film in data["results"]:
#     print(film["release_date"], "|", film["title"])

try:
    response = httpx.get(url, params = params, timeout = 10)
    response.raise_for_status()
except httpx.HTTPError as error:
    print("TMDB call failed:", error)
else:
    data = response.json()
    print("Total results:", data["total_results"])
    for film in data["results"]:
        print(film["release_date"], "|", film["title"])
