import hashlib
import re
import time
from collections.abc import Mapping

from langchain_core.documents import Document

from app.shared.chunking.config import ChunkingConfig
from app.shared.chunking.schema import ChunkResponse, ChunkingConfigurationResponse, ChunkingResponse, ChunkingStatistics
from app.shared.chunking.splitter import build_splitter
from app.shared.text_processing.schema import ProcessedDocument
from app.shared.text_processing.service import process_text


def normalize_text(text: str) -> str:
    return process_text(text).normalized_content


def _word_count(value: str) -> int:
    return len(re.findall(r"\S+", value))


def chunk_text(
    text: str,
    config: ChunkingConfig | None = None,
    document_id: str | None = None,
    metadata: Mapping[str, object] | None = None,
    processed_document: ProcessedDocument | None = None,
) -> ChunkingResponse:
    started = time.perf_counter()
    config = config or ChunkingConfig()
    processed = processed_document or process_text(text, document_id=document_id, metadata=metadata)
    normalized = processed.normalized_content
    document_id = processed.document_id
    base_metadata = {
        **processed.metadata,
        "processing_version": processed.processing_version,
        "processing_statistics": processed.statistics.model_dump(),
        **dict(metadata or {}),
    }
    source_document = Document(page_content=normalized, metadata=base_metadata)
    documents = build_splitter(config).create_documents(
        [source_document.page_content], metadatas=[source_document.metadata]
    )
    chunks: list[ChunkResponse] = []
    previous_end: int | None = None
    actual_overlaps: list[int] = []
    for index, document in enumerate(documents):
        content = document.page_content
        start_index = document.metadata.get("start_index") if config.add_start_index else None
        if start_index is not None and start_index < 0:
            start_index = None
        if start_index is None:
            search_from = max(0, (previous_end or 0) - config.chunk_overlap)
            found = normalized.find(content, search_from)
            start_index = found if found >= 0 else None
        end_index = start_index + len(content) if start_index is not None else None
        actual_overlap = max(0, previous_end - start_index) if previous_end is not None and start_index is not None else None
        if actual_overlap is not None:
            actual_overlaps.append(actual_overlap)
        chunk_metadata = {**base_metadata, "chunk_index": index}
        chunk_id = hashlib.sha256(f"{document_id}:{index}:{content}".encode("utf-8")).hexdigest()
        chunks.append(ChunkResponse(chunk_id=chunk_id, document_id=document_id, chunk_index=index, content=content, character_count=len(content), word_count=_word_count(content), start_index=start_index, end_index=end_index, actual_overlap=actual_overlap, metadata=chunk_metadata))
        previous_end = end_index
    sizes = [chunk.character_count for chunk in chunks]
    configuration = ChunkingConfigurationResponse(strategy=config.strategy, chunk_size=config.chunk_size, chunk_overlap=config.chunk_overlap, separators=list(config.separators), keep_separator=config.keep_separator, add_start_index=config.add_start_index, strip_whitespace=config.strip_whitespace)
    statistics = ChunkingStatistics(original_character_count=len(normalized), original_word_count=_word_count(normalized), total_chunks=len(chunks), minimum_chunk_size=min(sizes), maximum_chunk_size=max(sizes), average_chunk_size=round(sum(sizes) / len(sizes), 2), total_chunk_characters=sum(sizes), configured_overlap=config.chunk_overlap, actual_overlaps=actual_overlaps, average_actual_overlap=round(sum(actual_overlaps) / len(actual_overlaps), 2) if actual_overlaps else None, latency_ms=round((time.perf_counter() - started) * 1000, 2))
    return ChunkingResponse(configuration=configuration, normalized_text=normalized, chunks=chunks, statistics=statistics)
