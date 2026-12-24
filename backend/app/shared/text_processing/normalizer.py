from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from typing import Any

import yaml
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from markdown_it.token import Token


_FRONTMATTER_RE = re.compile(
    r"\A---[ \t]*(?:\r?\n)(.*?)(?:\r?\n)---[ \t]*(?:\r?\n|\Z)",
    re.DOTALL,
)
_WORD_RE = re.compile(r"\b[\w]+(?:['’\-][\w]+)*\b", re.UNICODE)
_MARKDOWN = MarkdownIt("default", {"html": True})


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def extract_frontmatter(raw_content: str) -> tuple[str, dict[str, object]]:
    """Remove only a valid YAML frontmatter block at the start of a document."""

    match = _FRONTMATTER_RE.match(raw_content.lstrip("\ufeff"))
    if not match:
        return raw_content, {}
    try:
        parsed = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return raw_content, {}
    if parsed is not None and not isinstance(parsed, dict):
        return raw_content, {}
    body_start = match.end()
    if raw_content.startswith("\ufeff"):
        body_start -= 1
    return raw_content[body_start:], _json_safe(parsed or {})


def _html_to_text(markup: str) -> str:
    soup = BeautifulSoup(markup, "html.parser")
    for element in soup(["script", "style", "noscript", "template"]):
        element.decompose()
    return soup.get_text("\n", strip=False)


def _token_attribute(token: Token, name: str) -> str | None:
    if not token.attrs:
        return None
    value = token.attrs.get(name)
    return str(value) if value is not None else None


def _inline_to_text(tokens: Iterable[Token], references: list[str]) -> str:
    output: list[str] = []
    link_starts: list[tuple[int, str | None]] = []

    for token in tokens:
        token_type = token.type
        if token_type in {"text", "code_inline", "entity"}:
            output.append(token.content)
        elif token_type == "html_inline":
            output.append(_html_to_text(token.content))
        elif token_type in {"softbreak", "hardbreak"}:
            output.append("\n")
        elif token_type == "link_open":
            link_starts.append((len(output), _token_attribute(token, "href")))
        elif token_type == "link_close" and link_starts:
            start, href = link_starts.pop()
            if href:
                references.append(href)
                label = "".join(output[start:]).strip()
                if href not in label:
                    output.append(f" ({href})")
        elif token_type == "image":
            alt = _token_attribute(token, "alt") or ""
            src = _token_attribute(token, "src")
            output.append(alt)
            if src:
                references.append(src)
                output.append(f" ({src})")
    return "".join(output)


def markdown_to_plain_text(markdown: str) -> tuple[str, int, int, list[str]]:
    """Render Markdown tokens into readable text while retaining content."""

    tokens = _MARKDOWN.parse(markdown)
    blocks: list[str] = []
    current: list[str] = []
    references: list[str] = []
    heading_count = 0
    paragraph_count = 0

    def flush() -> None:
        value = "".join(current).strip()
        if value:
            blocks.append(value)
        current.clear()

    for token in tokens:
        token_type = token.type
        if token_type == "heading_open":
            flush()
            heading_count += 1
        elif token_type == "heading_close":
            flush()
        elif token_type == "paragraph_open":
            flush()
            paragraph_count += 1
        elif token_type == "paragraph_close":
            flush()
        elif token_type == "list_item_open":
            flush()
        elif token_type == "list_item_close":
            flush()
        elif token_type == "blockquote_open":
            flush()
        elif token_type == "blockquote_close":
            flush()
        elif token_type in {"hr", "table_open", "table_close", "thead_open", "thead_close", "tbody_open", "tbody_close"}:
            flush()
        elif token_type in {"tr_open", "tr_close"}:
            flush()
        elif token_type in {"th_open", "td_open"}:
            if current and not "".join(current).endswith(" | "):
                current.append(" | ")
        elif token_type in {"th_close", "td_close"}:
            current.append(" | ")
        elif token_type in {"fence", "code_block"}:
            flush()
            current.append(token.content)
            flush()
        elif token_type == "inline":
            current.append(_inline_to_text(token.children or [], references))
        elif token_type == "html_block":
            current.append(_html_to_text(token.content))

    flush()
    content = "\n\n".join(blocks)
    unique_references = list(dict.fromkeys(reference for reference in references if reference))
    return content, heading_count, paragraph_count, unique_references


def normalize_plain_text(value: str) -> str:
    value = unicodedata.normalize("NFC", value)
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    cleaned: list[str] = []
    for character in value:
        category = unicodedata.category(character)
        if character in {"\n", "\t"}:
            cleaned.append(character)
        elif category.startswith("C"):
            continue
        else:
            cleaned.append(character)
    lines = [re.sub(r"[ \t\f\v]+", " ", line).strip() for line in "".join(cleaned).split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def word_count(value: str) -> int:
    return len(_WORD_RE.findall(value))
