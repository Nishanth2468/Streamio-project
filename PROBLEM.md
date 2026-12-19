# Stremio Indian Catalogue Addon: the problem, broken down

This file is my understanding of the problem, written before any code.
Read it top to bottom. If anything here is wrong or unclear, tell me and we fix the understanding first.

---

## 1. The big problem

**Goal:** when your friend opens Stremio, he sees rows like these on his home screen (the Board):

- Featured - Movie / Featured - Series
- Popular - Movie / Popular - Series
- Latest Hindi - Movie / Latest Hindi - Series
- Latest Telugu - Movie / Latest Telugu - Series

Each row is filled with real titles and posters, and when he clicks one, Torrentio (with TorBox) finds streams so he can play it.

**What we are building:** only the part that fills the rows (a *catalogue addon*).
We are NOT building the streaming part. Torrentio already does that.

---

## 2. How the pieces talk to each other (the world we live in)

```
 Stremio app  --(1) "who are you?"------------------>  OUR ADDON (a web server)
              <-- manifest.json (name, rows) --------

 Stremio app  --(2) "give me row latest_telugu_movie"> OUR ADDON
                                                        |
                                                        | (3) "newest Telugu films?"
                                                        v
                                                      TMDB API (free movie database)
                                                        |
                                                        | (4) titles, posters, ids
                                                        v
 Stremio app  <--(5) list of films in Stremio format-- OUR ADDON

 Stremio app  --(6) "streams for tt1234567?"-------->  Torrentio  (not our job)
```

Key facts this picture shows:

- **An addon is just a web server.** Stremio visits a few URLs and expects JSON back. Nothing magic.
- **Stremio only knows a few fixed URLs** (this is the "protocol", the rules both sides agree on):
  - `/manifest.json` : who the addon is and which rows it has
  - `/catalog/{type}/{id}.json` : the films for one row (type is `movie` or `series`)
- **TMDB is our data source.** It needs a free API key, which must stay secret.
- **IMDb ids (`tt...`) are the glue.** Torrentio finds streams by IMDb id. If our films don't carry the right `tt` id, clicking them plays nothing.
- **It must be running whenever someone uses it.** On your PC while building, on Render (a free host) when your friend uses it.

---

## 3. Constraints (rules we must respect)

1. Your TMDB key never goes into code or into the public GitHub repo. It lives in a `.env` file that git ignores.
2. Your ISP blocks TMDB, so WARP must be on while testing locally.
3. Stremio's row must never crash. If TMDB fails, we send an empty row, not an error.
4. Zero cost: free TMDB key, free Render hosting.

---

## 4. The sub-problems, in order

Each one is small, has a clear input and output, and builds on the one before.
We finish and test one before starting the next.

### Sub-problem 0: a server that answers (DONE)
- **Input:** someone visits `/`
- **Output:** `{"hello": "Mentalist"}`
- **Why first:** proves Python, FastAPI and uvicorn work on your machine.
- **Concepts:** web server, route, decorator, JSON.

### Sub-problem 1: the manifest (CURRENT)
- **Input:** Stremio visits `/manifest.json`
- **Output:** a JSON object describing the addon and listing ONE row (Latest Telugu - Movie)
- **Done when:** the browser shows it, and Stremio can install the addon (the row will be empty or broken, and that is expected).
- **Concepts:** protocol / API contract, the meaning of each manifest key.

### Sub-problem 2: a row with FAKE films
- **Input:** Stremio visits `/catalog/movie/latest_telugu_movie.json`
- **Output:** `{"metas": [ ...2 or 3 films we typed by hand... ]}`
- **Why fake first:** we test the Stremio side alone, without TMDB, so if something breaks we know where.
- **Done when:** the row shows those films in Stremio, and clicking one shows Torrentio streams (use real `tt` ids, e.g. copied from IMDb).
- **Concepts:** path parameters (`{type}`, `{id}`), the "meta" object shape, CORS.

### Sub-problem 3: keep the TMDB key secret
- **Input:** a `.env` file with `TMDB_API_KEY=...`
- **Output:** Python can read the key; git never sees it.
- **Concepts:** environment variables, `.env`, `.gitignore`, config.

### Sub-problem 4: ask TMDB for real films
- **Input:** "Telugu films, newest first, already released"
- **Output:** TMDB's raw JSON list printed in the terminal.
- **Concepts:** calling an external API with `httpx`, query parameters, async/await, timeouts, handling errors.

### Sub-problem 5: translate TMDB films into Stremio films
- **Input:** one TMDB film (id, title, poster path, date...)
- **Output:** one Stremio meta (`id: "tt..."`, `type`, `name`, `poster` URL...)
- **The tricky part:** TMDB's list does not include IMDb ids. We must ask TMDB a second question per film to get its `tt` id, and skip films that have none.
- **Concepts:** data mapping / transformation, external ids, doing many requests at once (concurrency).

### Sub-problem 6: plug real data into the row
- Replace the fake films from sub-problem 2 with sub-problems 4 + 5.
- **Done when:** the Latest Telugu row in Stremio shows real 2026 films that play.

### Sub-problem 7: all 8 rows
- Describe each row as data (id, name, type, which TMDB endpoint) instead of copy-pasting code 8 times.
- **Concepts:** data-driven design, lookup tables (dict), paging with `skip`.

### Sub-problem 8: be fast and polite (caching)
- Remember each row's answer for a few hours so we don't call TMDB on every click.
- **Concepts:** in-memory cache, TTL (time to live), cache headers.

### Sub-problem 9: tests
- Check our code with fake TMDB answers, so tests run without internet.
- **Concepts:** pytest, mocking, test client.

### Sub-problem 10: put it online
- Deploy to Render, set the key there, install the Render URL in your friend's Stremio.
- **Concepts:** deployment, environment variables in production, cold starts.

---

## 5. How you'll know the whole thing is done

1. Your friend pastes one URL into Stremio on his phone or TV.
2. 8 rows appear with real posters.
3. He clicks a Telugu film and it plays through Torrentio + TorBox.
4. Your PC is off the whole time.

---

## 6. What to tell me after reading this

- Is this the problem you want to solve? Anything missing or wrong?
- Is the order of sub-problems right for how you learn?
- How do you want each sub-problem taught? For example: concept first then you code, or a skeleton with blanks, or a hint ladder (small hint, bigger hint, then answer).
