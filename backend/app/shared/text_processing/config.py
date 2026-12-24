from dataclasses import dataclass

from app.core.config import get_settings


@dataclass(frozen=True)
class TextProcessingConfig:
    processing_version: str
    max_input_characters: int
    default_source_type: str = "markdown"


def get_text_processing_config() -> TextProcessingConfig:
    settings = get_settings()
    return TextProcessingConfig(
        processing_version=settings.text_processing_version,
        max_input_characters=settings.text_processing_max_input_characters,
    )
