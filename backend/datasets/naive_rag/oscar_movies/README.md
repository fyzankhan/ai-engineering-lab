# Oscar Movies Dataset

This dataset contains normalized Academy Award-winning movie metadata collected for Module 01 — Naive RAG.

## Sources

- OscarBase: <https://api.oscarbase.com/> is the primary source for winning nominations, award categories, ceremony years, movie IDs, titles, release dates, genres, runtime, countries, and descriptions where provided by its public API.
- Wikidata: <https://query.wikidata.org/> is the preferred enrichment source for structured director, cast, country, language, and description metadata when a stable IMDb identifier can be matched.

OscarBase documents public read endpoints, pagination, a maximum page size of 100, and a rate limit of 100 requests per minute per IP. Its website describes the API as free/open access but does not publish a specific redistribution license in the API reference. The collector therefore records provenance and does not assume that all OscarBase fields are freely redistributable. Wikidata structured data is CC0; the generated manifest records that license and source attribution.

The collector uses bounded retries, timeouts, local response caching, and a descriptive User-Agent. It never uses an LLM and never fabricates missing fields. Missing values remain `null` or empty arrays.

## Rebuild

Run from `backend/`:

```powershell
python -m scripts.fetch_oscar_movies --limit 100
python -m scripts.generate_movie_posts
python -m scripts.seed_oscar_movies --dry-run
python -m scripts.seed_oscar_movies
```

The generated `movies.json`, `manifest.json`, and `posts/` directory are reproducible outputs of the collector and deterministic post generator. Review source permissions before redistributing generated description text.

