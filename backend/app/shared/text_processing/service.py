from __future__ import annotations

import hashlib
import time
from collections.abc import Mapping

from app.shared.text_processing.config import get_text_processing_config
from app.shared.text_processing.normalizer import (
    extract_frontmatter,
    markdown_to_plain_text,
    normalize_plain_text,
    word_count,
)
from app.shared.text_processing.schema import ProcessedDocument, TextProcessingStatistics


def process_text(
    raw_content: str,
    *,
    document_id: str | None = None,
    source_type: str = "markdown",
    source_id: str | None = None,
    title: str | None = None,
    metadata: Mapping[str, object] | None = None,
) -> ProcessedDocument:
    started = time.perf_counter()
    config = get_text_processing_config()
    if not raw_content or not raw_content.strip():
        raise ValueError("raw_content must not be empty")
    if len(raw_content) > config.max_input_characters:
        raise ValueError(
            f"raw_content exceeds the {config.max_input_characters} character limit"
        )

    markdown_body, frontmatter = extract_frontmatter(raw_content)
    rendered, heading_count, paragraph_count, references = markdown_to_plain_text(markdown_body)
    normalized = normalize_plain_text(rendered)
    if not normalized:
        raise ValueError("raw_content contains no readable content after processing")

    frontmatter_title = frontmatter.get("title")
    effective_title = title or (str(frontmatter_title) if frontmatter_title is not None else None)
    combined_metadata = dict(metadata or {})
    if frontmatter:
        combined_metadata.setdefault("frontmatter", frontmatter)
    if references:
        combined_metadata.setdefault("source_references", references)

    effective_document_id = document_id or hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    original_character_count = len(raw_content)
    normalized_character_count = len(normalized)
    reduction = (
        ((original_character_count - normalized_character_count) / original_character_count) * 100
        if original_character_count
        else 0.0
    )
    statistics = TextProcessingStatistics(
        original_character_count=original_character_count,
        normalized_character_count=normalized_character_count,
        original_word_count=word_count(raw_content),
        normalized_word_count=word_count(normalized),
        paragraph_count=paragraph_count,
        heading_count=heading_count,
        character_reduction_percentage=round(reduction, 2),
        processing_duration_ms=duration_ms,
    )
    return ProcessedDocument(
        document_id=effective_document_id,
        source_type=source_type.strip() or config.default_source_type,
        source_id=source_id,
        title=effective_title,
        raw_content=raw_content,
        normalized_content=normalized,
        metadata=combined_metadata,
        statistics=statistics,
        processing_version=config.processing_version,
        processing_duration_ms=duration_ms,
    )
