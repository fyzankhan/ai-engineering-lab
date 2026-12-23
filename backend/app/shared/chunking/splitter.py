from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.shared.chunking.config import ChunkingConfig


def build_splitter(config: ChunkingConfig) -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        separators=list(config.separators),
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        length_function=len,
        keep_separator=config.keep_separator,
        add_start_index=config.add_start_index,
        strip_whitespace=config.strip_whitespace,
    )
