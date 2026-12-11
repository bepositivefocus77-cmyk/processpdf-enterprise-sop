
from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from reportlab.platypus import Paragraph, Spacer

from .helpers import _clean_text, _safe_url
from .styles import STYLES


# ============================================================
# SOURCE EXTRACTION
# ============================================================

def _source_url(source: Any) -> str:
    """Extract a URL from a source object or string."""

    if source is None:
        return ""

    if isinstance(source, str):
        return _clean_text(source)

    if isinstance(source, dict):
        return _clean_text(
            source.get("url")
            or source.get("link")
            or source.get("source_url")
            or ""
        )

    return ""


def _source_title(source: Any) -> str:
    """Extract a human-readable title from a source."""

    if source is None:
        return ""

    if isinstance(source, str):
        return ""

    if isinstance(source, dict):
        return _clean_text(
            source.get("title")
            or source.get("name")
            or source.get("source")
            or source.get("site")
            or ""
        )

    return ""


# ============================================================
# URL VALIDATION
# ============================================================

def _is_valid_http_url(url: Any) -> bool:
    """Return True when the value is a valid HTTP/HTTPS URL."""

    url = _clean_text(url)

    if not url:
        return False

    try:
        parsed = urlparse(url)
    except Exception:
        return False

    if parsed.scheme not in {"http", "https"}:
        return False

    if not parsed.netloc:
        return False

    return True


def _normalize_url(url: Any) -> str:
    """
    Clean and validate a source URL.

    Returns an empty string when the URL is invalid.
    """

    url = _clean_text(url)

    if not url:
        return ""

    if not _is_valid_http_url(url):
        return ""

    try:
        safe = _safe_url(url)
    except Exception:
        safe = url

    return _clean_text(safe)


# ============================================================
# SOURCE DEDUPLICATION
# ============================================================

def _source_key(url: str) -> str:
    """Create a normalized comparison key for a URL."""

    return url.strip().rstrip("/").lower()


def _deduplicate_sources(
    sources: list[Any],
) -> list[dict[str, str]]:
    """
    Normalize and deduplicate sources while preserving order.
    """

    unique: list[dict[str, str]] = []
    seen: set[str] = set()

    for source in sources:
        url = _normalize_url(
            _source_url(source)
        )

        if not url:
            continue

        key = _source_key(url)

        if key in seen:
            continue

        seen.add(key)

        title = _source_title(source)

        unique.append(
            {
                "title": title,
                "url": url,
            }
        )

    return unique


# ============================================================
# COLLECT SOURCES
# ============================================================

def _collect_sources(
    tutorial: dict[str, Any],
) -> list[dict[str, str]]:
    """
    Collect sources from the tutorial and from individual steps.

    Sources from the tutorial-level `sources` field are collected
    first, followed by step-level sources.
    """

    collected: list[Any] = []

    # --------------------------------------------------------
    # Tutorial-level sources
    # --------------------------------------------------------

    tutorial_sources = (
        tutorial.get("sources")
        or tutorial.get("references")
        or tutorial.get("source_urls")
        or []
    )

    if isinstance(
        tutorial_sources,
        dict,
    ):
        tutorial_sources = list(
            tutorial_sources.values()
        )

    if isinstance(
        tutorial_sources,
        str,
    ):
        tutorial_sources = [
            tutorial_sources
        ]

    if isinstance(
        tutorial_sources,
        (list, tuple),
    ):
        collected.extend(
            tutorial_sources
        )

    # --------------------------------------------------------
    # Step-level sources
    # --------------------------------------------------------

    steps = (
        tutorial.get("steps")
        or tutorial.get("tutorial_steps")
        or []
    )

    if isinstance(steps, dict):
        steps = list(
            steps.values()
        )

    if isinstance(steps, dict):
        steps = [steps]

    if isinstance(
        steps,
        (list, tuple),
    ):
        for step in steps:
            if not isinstance(
                step,
                dict,
            ):
                continue

            step_source = (
                step.get("source")
                or step.get("source_url")
                or step.get("reference")
                or step.get("url")
            )

            if step_source:
                collected.append(
                    step_source
                )

            step_sources = (
                step.get("sources")
                or step.get("references")
                or []
            )

            if isinstance(
                step_sources,
                str,
            ):
                step_sources = [
                    step_sources
                ]

            if isinstance(
                step_sources,
                (list, tuple),
            ):
                collected.extend(
                    step_sources
                )

    return _deduplicate_sources(
        collected
    )


# ============================================================
# SOURCE DISPLAY TEXT
# ============================================================

def _display_source_title(
    source: dict[str, str],
) -> str:
    """
    Choose a readable title for a source.

    If the source has no title, the URL itself is used.
    """

    title = _clean_text(
        source.get("title")
    )

    url = _clean_text(
        source.get("url")
    )

    return title or url


def _escape_source_text(
    text: str,
) -> str:
    """
    Escape text that will be inserted into a ReportLab
    Paragraph.
    """

    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


# ============================================================
# RENDER INDIVIDUAL SOURCE
# ============================================================

def _render_source(
    source: dict[str, str],
    number: int,
) -> list:
    """Render one source reference."""

    url = _clean_text(
        source.get("url")
    )

    if not _is_valid_http_url(url):
        return []

    title = _display_source_title(
        source
    )

    title = _escape_source_text(
        title
    )

    safe_url = _escape_source_text(
        url
    )

    text = (
        f"<b>{number}.</b> "
        f'<link href="{safe_url}" '
        f'color="#2563EB">{title}</link>'
        f"<br/>"
        f'<font size="7">{safe_url}</font>'
    )

    return [
        Paragraph(
            text,
            STYLES["final_source"],
        ),
        Spacer(1, 2),
    ]


# ============================================================
# FINAL SOURCES SECTION
# ============================================================

def _render_final_sources(
    sources: Any,
) -> list:
    """
    Render the final Sources & References section.

    The input may be:
        - a tutorial dictionary
        - a list of source dictionaries
        - a list of URLs
    """

    # --------------------------------------------------------
    # Accept a complete tutorial dictionary
    # --------------------------------------------------------

    if isinstance(
        sources,
        dict,
    ):
        sources = _collect_sources(
            sources
        )

    # --------------------------------------------------------
    # Normalize list input
    # --------------------------------------------------------

    if isinstance(
        sources,
        str,
    ):
        sources = [sources]

    if not sources:
        return []

    normalized = _deduplicate_sources(
        list(sources)
    )

    if not normalized:
        return []

    story = []

    story.append(
        Spacer(1, 12)
    )

    story.append(
        Paragraph(
            "Sources & References",
            STYLES["section"],
        )
    )

    story.append(
        Paragraph(
            "The following sources were used "
            "to research and prepare this tutorial.",
            STYLES["small"],
        )
    )

    story.append(
        Spacer(1, 5)
    )

    for index, source in enumerate(
        normalized,
        start=1,
    ):
        story.extend(
            _render_source(
                source,
                index,
            )
        )

    return story


# ============================================================
# PUBLIC EXPORTS
# ============================================================

__all__ = [
    "_source_url",
    "_source_title",
    "_is_valid_http_url",
    "_normalize_url",
    "_deduplicate_sources",
    "_collect_sources",
    "_render_source",
    "_render_final_sources",
]

