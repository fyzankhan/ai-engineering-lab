"""Fetch and normalize Oscar-winning movie metadata without an LLM."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OSCARBASE = "https://api.oscarbase.com/api"
WIKIDATA = "https://query.wikidata.org/sparql"
USER_AGENT = "rag-engineering-lab/0.1 (Oscar dataset research; local development)"
DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "datasets" / "naive_rag" / "oscar_movies"
GENRE_CATEGORIES = ["Action", "Adventure", "Animation", "Comedy", "Drama", "Science Fiction", "Thriller", "Horror", "Romance", "Crime", "Fantasy", "Documentary"]


class Collector:
    def __init__(self, cache_dir: Path, delay_seconds: float = 0.7, timeout: int = 20, retries: int = 3):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.delay_seconds = delay_seconds
        self.timeout = timeout
        self.retries = retries
        self._last_oscar_request = 0.0

    def get_json(self, url: str, *, oscarbase: bool = False) -> dict[str, Any]:
        cache_path = self.cache_dir / f"{hashlib.sha256(url.encode()).hexdigest()}.json"
        if cache_path.exists():
            return json.loads(cache_path.read_text(encoding="utf-8"))
        if oscarbase:
            wait = self.delay_seconds - (time.monotonic() - self._last_oscar_request)
            if wait > 0:
                time.sleep(wait)
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                request = Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
                with urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                if oscarbase:
                    self._last_oscar_request = time.monotonic()
                return payload
            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
                last_error = exc
                if attempt + 1 < self.retries:
                    time.sleep(2**attempt)
        raise RuntimeError(f"Request failed after {self.retries} attempts: {url}") from last_error


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", normalized).strip("-") or "movie"


def category_for_genres(genres: list[str]) -> str:
    normalized = {genre.casefold().replace("-", " ").strip() for genre in genres}
    aliases = {"science fiction": "Science Fiction", "sci-fi": "Science Fiction"}
    for category in GENRE_CATEGORIES:
        if category.casefold() in normalized or category.casefold() in {aliases.get(item, item) for item in normalized}:
            return category
    return "Other"


def normalize_movie(movie: dict[str, Any], *, source_url: str, retrieved_at: str, wikidata: dict[str, Any] | None = None) -> dict[str, Any]:
    nominations = movie.get("nominations") or []
    wins = [item for item in nominations if item.get("winner") is True]
    directors = [item.get("nominee") for item in wins if "direct" in str(item.get("category", "")).casefold() and item.get("nominee")]
    cast = list(dict.fromkeys(item.get("nominee") for item in nominations if any(term in str(item.get("category", "")).casefold() for term in ("actor", "actress")) and item.get("nominee")))
    awards = [{"nomination_id": item.get("id"), "category": item.get("category"), "ceremony_year": item.get("ceremony_year"), "winner": bool(item.get("winner")), "nominee": item.get("nominee")} for item in nominations]
    wikidata = wikidata or {}
    genres = [str(item) for item in (movie.get("genres") or []) if item]
    title = str(movie.get("title") or "").strip()
    release_date = movie.get("release_date") or ""
    release_year = int(release_date[:4]) if str(release_date)[:4].isdigit() else None
    return {
        "external_movie_id": str(movie.get("id")) if movie.get("id") is not None else None,
        "imdb_id": movie.get("imdb_id"),
        "title": title,
        "slug": slugify(title),
        "release_year": release_year,
        "director": wikidata.get("director") or (directors[0] if directors else None),
        "cast": wikidata.get("cast") or list(dict.fromkeys(cast)),
        "genres": genres,
        "primary_category": category_for_genres(genres),
        "runtime_minutes": movie.get("runtime"),
        "country": wikidata.get("country") or movie.get("origin_country") or [],
        "language": wikidata.get("language") or [],
        "academy_award_nominations": len(nominations),
        "academy_award_wins": len(wins),
        "award_categories": awards,
        "description": wikidata.get("description"),
        "sources": {"oscarbase": source_url, "wikidata": wikidata.get("source_url")},
        "retrieved_at": retrieved_at,
    }


def fetch_candidate_ids(collector: Collector, candidate_limit: int) -> list[int]:
    ids: list[int] = []
    seen: set[int] = set()
    best_picture_url = f"{OSCARBASE}/nominations?{urlencode({'category': 'Best Picture', 'winner': 'true', 'limit': 100, 'page': 1})}"
    best_picture = collector.get_json(best_picture_url, oscarbase=True).get("data", [])
    for record in best_picture:
        if record.get("movie_id") and record["movie_id"] not in seen:
            seen.add(record["movie_id"])
            ids.append(record["movie_id"])
    stats_url = f"{OSCARBASE}/stats/top-movies?{urlencode({'sort': 'wins', 'limit': 100})}"
    for record in collector.get_json(stats_url, oscarbase=True).get("data", []):
        movie_id = record.get("movie_id")
        if movie_id and movie_id not in seen:
            seen.add(movie_id)
            ids.append(movie_id)
        if len(ids) >= candidate_limit:
            break
    page = 1
    while len(ids) < candidate_limit:
        nominations_url = f"{OSCARBASE}/nominations?{urlencode({'winner': 'true', 'limit': 100, 'page': page})}"
        records = collector.get_json(nominations_url, oscarbase=True).get("data", [])
        if not records:
            break
        for record in records:
            movie_id = record.get("movie_id")
            if movie_id and movie_id not in seen:
                seen.add(movie_id)
                ids.append(movie_id)
                if len(ids) >= candidate_limit:
                    break
        page += 1
    return ids[:candidate_limit]


def enrich_wikidata(collector: Collector, movies: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    imdb_ids = [movie.get("imdb_id") for movie in movies if movie.get("imdb_id")]
    if not imdb_ids:
        return {}
    values = " ".join(json.dumps(item) for item in imdb_ids)
    query = f'''SELECT ?imdb (SAMPLE(?directorLabel) AS ?directorName) (GROUP_CONCAT(DISTINCT ?castLabel; separator="|") AS ?castNames) (GROUP_CONCAT(DISTINCT ?countryLabel; separator="|") AS ?countryNames) (GROUP_CONCAT(DISTINCT ?languageLabel; separator="|") AS ?languageNames) (SAMPLE(?description) AS ?descriptionText) WHERE {{ VALUES ?imdb {{ {values} }} ?item wdt:P345 ?imdb. OPTIONAL {{ ?item wdt:P57 ?director. }} OPTIONAL {{ ?item wdt:P161 ?cast. }} OPTIONAL {{ ?item wdt:P495 ?country. }} OPTIONAL {{ ?item wdt:P364 ?language. }} OPTIONAL {{ ?item schema:description ?description. FILTER(LANG(?description) = "en") }} SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }} GROUP BY ?imdb'''
    url = f"{WIKIDATA}?{urlencode({'query': query, 'format': 'json'})}"
    try:
        payload = collector.get_json(url)
    except RuntimeError:
        return {}
    result: dict[str, dict[str, Any]] = {}
    for binding in payload.get("results", {}).get("bindings", []):
        value = lambda key: binding.get(key, {}).get("value")
        split = lambda key: [item for item in (value(key) or "").split("|") if item]
        imdb = value("imdb")
        if imdb:
            result[imdb] = {"director": value("directorName"), "cast": split("castNames"), "country": split("countryNames"), "language": split("languageNames"), "description": value("descriptionText"), "source_url": f"https://www.wikidata.org/wiki/Special:Search?search={imdb}"}
    return result


def build_manifest(movies: list[dict[str, Any]], *, failed_records: list[dict[str, Any]], generated_posts: int = 0) -> dict[str, Any]:
    years = [movie["release_year"] for movie in movies if movie.get("release_year")]
    missing = {field: sum(1 for movie in movies if not movie.get(field)) for field in ("release_year", "director", "cast", "runtime_minutes", "country", "language", "description")}
    return {"dataset_name": "Oscar Movies for Naive RAG", "dataset_version": "0.1.0", "generation_date": datetime.now(UTC).date().isoformat(), "data_sources": [{"name": "OscarBase", "url": "https://api.oscarbase.com/", "role": "primary Oscar nominations and movie metadata", "license_note": "API describes public/free read access; no explicit redistribution license was published in the reference inspected."}, {"name": "Wikidata", "url": "https://query.wikidata.org/", "role": "preferred structured metadata enrichment", "license": "CC0"}], "total_movies": len(movies), "total_categories": 13, "total_generated_posts": generated_posts, "release_year_range": {"min": min(years) if years else None, "max": max(years) if years else None}, "missing_metadata_statistics": missing, "failed_records": failed_records, "total_characters": 0, "total_words": 0}


def fetch_dataset(limit: int = 100, output_dir: Path = DEFAULT_ROOT) -> list[dict[str, Any]]:
    collector = Collector(output_dir / ".cache")
    retrieved_at = datetime.now(UTC).isoformat()
    candidate_ids = fetch_candidate_ids(collector, limit)
    movies: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []
    for movie_id in candidate_ids:
        url = f"{OSCARBASE}/movies/{movie_id}"
        try:
            data = collector.get_json(url, oscarbase=True).get("data", {})
            if data.get("title"):
                movies.append(normalize_movie(data, source_url=url, retrieved_at=retrieved_at))
        except RuntimeError as exc:
            failed.append({"movie_id": movie_id, "error": str(exc)})
    wikidata = enrich_wikidata(collector, movies)
    for movie in movies:
        imdb = movie.pop("imdb_id", None)
        if imdb and imdb in wikidata:
            enrichment = wikidata[imdb]
            for key in ("director", "cast", "country", "language", "description"):
                if enrichment.get(key):
                    movie[key] = enrichment[key]
            movie["sources"]["wikidata"] = enrichment.get("source_url")
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "movies.json").write_text(json.dumps(movies, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "manifest.json").write_text(json.dumps(build_manifest(movies, failed_records=failed), ensure_ascii=False, indent=2), encoding="utf-8")
    return movies


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    movies = fetch_dataset(args.limit, args.output_dir)
    print(f"Collected {len(movies)} unique movie records into {args.output_dir}")


if __name__ == "__main__":
    main()
