from enum import Enum


class IndexingStatus(str, Enum):
    NOT_INDEXED = "not_indexed"
    INDEXING = "indexing"
    INDEXED = "indexed"
    OUTDATED = "outdated"
    FAILED = "failed"
