
from __future__ import annotations

import re
from typing import Any

from reportlab.lib import colors
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

from .helpers import _as_list, _clean_text
from .styles import (
    BACKGROUND,
    BORDER,
    CONTENT_WIDTH,
    PRIMARY,
    PRIMARY_LIGHT,
    STYLES,
)


# ============================================================
# QUESTION CLEANING
# ============================================================

def _remove_duplicate_number(
    text: Any,
    number: int,
) -> str:
    """
    Remove an existing question number from the beginning
    of a question.

    Examples:
        '1. What is AI?'      -> 'What is AI?'
        '1) What is AI?'      -> 'What is AI?'
        '1 - What is AI?'     -> 'What is AI?'
        '1: What is AI?'      -> 'What is AI?'
        '1. 1. What is AI?'  -> 'What is AI?'
    """

    text = _clean_text(text)

    if not text:
        return ""

    # --------------------------------------------------------
    # Repeated numbering
    #
    # Handles:
    # 1. 1. Question
    # 1) 1) Question
    # 1. 1) Question
    # --------------------------------------------------------

    pattern = rf"^\s*(?:{number}\s*[\.\):\-]\s*)+"

    text = re.sub(
        pattern,
        "",
        text,
        flags=re.IGNORECASE,
    )

    # --------------------------------------------------------
    # Generic leading number
    #
    # This also handles cases where the model supplied a
    # different number than the renderer will use.
    #
    # Example:
    # 7. What is reinforcement learning?
    # -> What is reinforcement learning?
    # --------------------------------------------------------

    text = re.sub(
        r"^\s*\d+\s*[\.\):\-]\s*",
        "",
        text,
        count=1,
    )

    return text.strip()


def _clean_question(
    question: Any,
    number: int,
) -> str:
    """Clean and normalize a practice question."""
    if isinstance(question, dict):
        text = (
            question.get("question")
            or question.get("text")
            or question.get("prompt")
            or question.get("description")
            or question.get("content")
            or ""
        )
    else:
        text = question

    text = _clean_text(text)

    if not text:
        return ""

    text = _remove_duplicate_number(
        text,
        number,
    )

    return text


# ============================================================
# PRACTICE QUESTION EXTRACTION
# ============================================================

def _get_practice_questions(
    tutorial: dict[str, Any],
) -> list:
    """
    Extract practice questions from the tutorial JSON.

    Supports several common field names so the PDF builder
    remains compatible with different LLM outputs.
    """

    questions = (
        tutorial.get("practice_questions")
        or tutorial.get("practice")
        or tutorial.get("questions")
        or tutorial.get("exercises")
        or tutorial.get("practice_problems")
    )

    if not questions:
        return []

    if isinstance(questions, dict):
        # Common structure:
        # {
        #   "questions": [...]
        # }
        nested = (
            questions.get("questions")
            or questions.get("items")
            or questions.get("problems")
        )

        if nested:
            questions = nested
        else:
            questions = list(
                questions.values()
            )

    if isinstance(questions, str):
        questions = [questions]

    try:
        questions = _as_list(questions)
    except Exception:
        questions = [questions]

    return questions


# ============================================================
# QUESTION LIST
# ============================================================

def _normalize_questions(
    questions: Any,
) -> list[str]:
    """Clean questions and remove empty entries."""
    if not questions:
        return []

    normalized = []

    for index, question in enumerate(
        _as_list(questions),
        start=1,
    ):
        cleaned = _clean_question(
            question,
            index,
        )

        if cleaned:
            normalized.append(
                cleaned
            )

    return normalized


# ============================================================
# PRACTICE QUESTION RENDERING
# ============================================================

def _render_practice_questions(
    tutorial: dict[str, Any],
) -> list:
    """
    Render the practice-question section.

    Question numbers are generated here rather than trusted
    from the LLM output. This prevents duplicate numbering
    such as:

        1. 1. What is Q-learning?

    from appearing in the final PDF.
    """

    questions = _get_practice_questions(
        tutorial
    )

    questions = _normalize_questions(
        questions
    )

    if not questions:
        return []

    story = []

    # --------------------------------------------------------
    # Section heading
    # --------------------------------------------------------

    story.append(
        Spacer(1, 10)
    )

    story.append(
        Paragraph(
            "Practice Questions",
            STYLES["section"],
        )
    )

    story.append(
        Spacer(1, 4)
    )

    # --------------------------------------------------------
    # Introductory text
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Test your understanding with the "
            "following questions.",
            STYLES["body"],
        )
    )

    story.append(
        Spacer(1, 5)
    )

    # --------------------------------------------------------
    # Questions
    # --------------------------------------------------------

    for index, question in enumerate(
        questions,
        start=1,
    ):
        numbered_question = (
            f"<b>{index}.</b> "
            f"{question}"
        )

        story.append(
            Paragraph(
                numbered_question,
                STYLES["practice"],
            )
        )

    return story


# ============================================================
# OPTIONAL PRACTICE BOX
# ============================================================

def _render_practice_box(
    questions: list[str],
) -> list:
    """
    Render questions inside a lightly styled box.

    This helper is available for the builder if a compact
    practice layout is preferred.
    """

    if not questions:
        return []

    content = []

    for index, question in enumerate(
        questions,
        start=1,
    ):
        content.append(
            Paragraph(
                f"<b>{index}.</b> {question}",
                STYLES["practice"],
            )
        )

    table = Table(
        [[content]],
        colWidths=[CONTENT_WIDTH],
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    PRIMARY_LIGHT,
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.6,
                    PRIMARY,
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    return [
        table,
        Spacer(1, 8),
    ]


# ============================================================
# PUBLIC EXPORTS
# ============================================================

__all__ = [
    "_remove_duplicate_number",
    "_clean_question",
    "_get_practice_questions",
    "_normalize_questions",
    "_render_practice_questions",
    "_render_practice_box",
]
