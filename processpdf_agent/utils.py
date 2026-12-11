"""
Shared helpers.

content_hash() gives every chunk a deterministic Pinecone
vector ID, so re-running the pipeline on the same source text
upserts (overwrites) the same vector instead of creating duplicates.
"""

import ast
import hashlib
import json
import re
from typing import Any


def extract_json(text: Any) -> dict[str, Any]:
    """
    Robustly extract a dictionary from an LLM response.

    Handles:
    - Python dict passthrough
    - Normal JSON strings
    - ```json ... ``` fences
    - Extra prose before/after JSON
    - Python-style dictionaries using single quotes
    """

    # Already a dictionary
    if isinstance(text, dict):
        return text

    # Empty response
    if text is None:
        raise ValueError("LLM response is empty.")

    # Convert other types to string
    if not isinstance(text, str):
        text = str(text)

    cleaned = text.strip()

    if not cleaned:
        raise ValueError("LLM response is empty.")

    # Remove Markdown code fences
    cleaned = re.sub(
        r"^```(?:json|python)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned,
    )

    cleaned = cleaned.strip()

    # ---------------------------------------------------------
    # 1. Try direct JSON
    # ---------------------------------------------------------
    try:
        result = json.loads(cleaned)

        if isinstance(result, dict):
            return result

    except json.JSONDecodeError:
        pass

    # ---------------------------------------------------------
    # 2. Find the beginning of an object
    # ---------------------------------------------------------
    start = cleaned.find("{")

    if start == -1:
        raise ValueError(
            f"No JSON object found in response: {cleaned[:300]!r}"
        )

    # ---------------------------------------------------------
    # 3. Try JSONDecoder
    # ---------------------------------------------------------
    decoder = json.JSONDecoder()

    try:
        result, _ = decoder.raw_decode(cleaned[start:])

        if isinstance(result, dict):
            return result

    except json.JSONDecodeError:
        pass

    # ---------------------------------------------------------
    # 4. Try candidate objects
    # ---------------------------------------------------------
    for end in range(len(cleaned), start, -1):

        candidate = cleaned[start:end].strip()

        if not candidate.endswith("}"):
            continue

        # Try normal JSON
        try:
            result = json.loads(candidate)

            if isinstance(result, dict):
                return result

        except json.JSONDecodeError:
            pass

        # -----------------------------------------------------
        # 5. Try Python dictionary syntax
        # -----------------------------------------------------
        try:
            result = ast.literal_eval(candidate)

            if isinstance(result, dict):
                return result

        except (ValueError, SyntaxError):
            pass

    # ---------------------------------------------------------
    # 6. Nothing worked
    # ---------------------------------------------------------
    raise ValueError(
        "Could not parse LLM response as JSON/dict. "
        f"Response begins with: {cleaned[:500]!r}"
    )


def chunk_text(
    text: str,
    chunk_size: int = 700,
    overlap: int = 100,
) -> list[str]:
    """
    Word-based sliding-window chunking.

    Simple and dependency-free.
    """

    words = text.split()

    if not words:
        return []

    step = max(chunk_size - overlap, 1)

    chunks = []

    for i in range(0, len(words), step):

        chunk = " ".join(
            words[i : i + chunk_size]
        )

        if chunk.strip():
            chunks.append(chunk)

        if i + chunk_size >= len(words):
            break

    return chunks


def content_hash(*parts: str) -> str:
    """
    Generate a deterministic ID for content.

    Used as the Pinecone vector ID so identical content
    produces an idempotent upsert rather than duplicates.
    """

    joined = "||".join(parts)

    return hashlib.sha256(
        joined.encode("utf-8")
    ).hexdigest()


def safe_int(
    value: Any,
    default: int = 0,
) -> int:
    """
    Safely convert a value to an integer.
    """

    try:
        return int(value)

    except (TypeError, ValueError):
        return default