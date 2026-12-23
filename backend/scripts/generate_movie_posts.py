"""Generate deterministic Markdown posts from normalized Oscar movie records."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from scripts.fetch_oscar_movies import DEFAULT_ROOT, build_manifest, slugify


def format_list(values: list[Any]) -> str:
    return ", ".join(str(value) for value in values if value) or "Not available"


def award_lines(awards: list[dict[str, Any]], winner: bool) -> list[str]:
    lines = []
    seen = set()
    for award in awards:
        if bool(award.get("winner")) is not winner:
            continue
        key = (award.get("category"), award.get("ceremony_year"), award.get("nominee"))
        if key in seen:
            continue
        seen.add(key)
        lines.append(f"- {award.get('category') or 'Unknown category'} — ceremony {award.get('ceremony_year') or 'unknown'}" + (f" — {award['nominee']}" if award.get("nominee") else ""))
    return lines


def render_post(movie: dict[str, Any], slug: str) -> str:
    title = movie["title"]
    year = movie.get("release_year")
    lines = [f"---", f"title: {json.dumps(title, ensure_ascii=False)}", f"slug: {slug}", f"excerpt: {json.dumps(f'Facts and Academy Award history for {title}' + (f' ({year})' if year else ''), ensure_ascii=False)}", f"primary_category: {json.dumps(movie.get('primary_category') or 'Other')}", f"external_movie_id: {json.dumps(movie.get('external_movie_id'))}", "status: published", "---", "", f"# {title}{f' ({year})' if year else ''}", ""]
    description = movie.get("description")
    if description:
        lines += ["## Overview", "", "This post records sourced factual metadata for the film and its Academy Award history.", ""]
    info = []
    for label, key, suffix in (("Release year", "release_year", ""), ("Runtime", "runtime_minutes", " minutes"), ("Primary category", "primary_category", "")):
        if movie.get(key) is not None:
            info.append(f"- **{label}:** {movie[key]}{suffix}")
    if movie.get("country"):
        info.append(f"- **Country:** {format_list(movie['country'])}")
    if movie.get("language"):
        info.append(f"- **Language:** {format_list(movie['language'])}")
    if info:
        lines += ["## Movie Information", ""] + info + [""]
    if movie.get("director") or movie.get("cast"):
        lines += ["## Director and Cast", ""]
        if movie.get("director"):
            lines.append(f"- **Director:** {movie['director']}")
        if movie.get("cast"):
            lines.append(f"- **Oscar-recognized cast entries:** {format_list(movie['cast'])}")
        lines.append("")
    wins = award_lines(movie.get("award_categories", []), True)
    nominations = award_lines(movie.get("award_categories", []), False)
    if wins:
        lines += ["## Academy Awards", ""] + wins + [""]
    if nominations:
        lines += ["## Award Nominations", ""] + nominations + [""]
    if description:
        lines += ["## Movie Description", "", str(description), ""]
    if movie.get("genres"):
        lines += ["## Genres", "", f"{format_list(movie['genres'])}", ""]
    sources = movie.get("sources") or {}
    references = [f"- [OscarBase movie record]({sources['oscarbase']})" if sources.get("oscarbase") else "- OscarBase movie record unavailable"]
    if sources.get("wikidata"):
        references.append(f"- [Wikidata enrichment]({sources['wikidata']})")
    lines += ["## References", ""] + references + [""]
    return "\n".join(lines)


def generate_posts(input_path: Path = DEFAULT_ROOT / "movies.json", output_dir: Path = DEFAULT_ROOT / "posts") -> dict[str, Any]:
    movies = json.loads(input_path.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)
    used: set[str] = set()
    total_characters = 0
    total_words = 0
    for movie in movies:
        base = f"oscar-{slugify(movie['title'])}-{movie['release_year']}" if movie.get("release_year") else f"oscar-{slugify(movie['title'])}"
        slug = base
        counter = 2
        while slug in used:
            slug = f"{base}-{counter}"
            counter += 1
        used.add(slug)
        movie["post_slug"] = slug
        content = render_post(movie, slug)
        (output_dir / f"{slug}.md").write_text(content, encoding="utf-8")
        total_characters += len(content)
        total_words += len(re.findall(r"\b\w+\b", content))
    input_path.write_text(json.dumps(movies, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest_path = input_path.with_name("manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else build_manifest(movies, failed_records=[])
    manifest.update({"total_movies": len(movies), "total_generated_posts": len(movies), "total_characters": total_characters, "total_words": total_words})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_ROOT / "movies.json")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_ROOT / "posts")
    args = parser.parse_args()
    manifest = generate_posts(args.input, args.output_dir)
    print(f"Generated {manifest['total_generated_posts']} posts, {manifest['total_words']} words, {manifest['total_characters']} characters")


if __name__ == "__main__":
    main()
