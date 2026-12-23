from app.modules.naive_rag.indexing.enums import IndexingStatus

ALLOWED_TRANSITIONS: dict[IndexingStatus, set[IndexingStatus]] = {
    IndexingStatus.NOT_INDEXED: {IndexingStatus.INDEXING},
    IndexingStatus.INDEXING: {IndexingStatus.INDEXED, IndexingStatus.FAILED},
    IndexingStatus.INDEXED: {
        IndexingStatus.OUTDATED,
        IndexingStatus.INDEXING,
        IndexingStatus.NOT_INDEXED,
    },
    IndexingStatus.OUTDATED: {IndexingStatus.INDEXING, IndexingStatus.NOT_INDEXED},
    IndexingStatus.FAILED: {IndexingStatus.INDEXING, IndexingStatus.NOT_INDEXED},
}


def can_transition(current: IndexingStatus | str, target: IndexingStatus | str) -> bool:
    return IndexingStatus(target) in ALLOWED_TRANSITIONS[IndexingStatus(current)]


def validate_transition(
    current: IndexingStatus | str, target: IndexingStatus | str
) -> None:
    if not can_transition(current, target):
        raise ValueError(f"Invalid indexing transition: {current} -> {target}")
