from dataclasses import dataclass


@dataclass(frozen=True)
class ChunkingConfig:
    strategy: str = "recursive_character"
    chunk_size: int = 500
    chunk_overlap: int = 100
    separators: tuple[str, ...] = ("\n\n", "\n", " ", "")
    keep_separator: bool = True
    add_start_index: bool = True
    strip_whitespace: bool = True

    def __post_init__(self) -> None:
        if self.strategy != "recursive_character":
            raise ValueError("Only recursive_character chunking is supported")
        if self.chunk_size < 1 or self.chunk_size > 100_000:
            raise ValueError("chunk_size must be between 1 and 100000")
        if self.chunk_overlap < 0 or self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
