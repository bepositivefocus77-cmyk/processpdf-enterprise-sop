
from __future__ import annotations

from typing import Any

from reportlab.lib import colors
from reportlab.platypus import (
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .helpers import _as_list, _clean_text
from .styles import (
    BACKGROUND,
    BORDER,
    CONTENT_WIDTH,
    PRIMARY,
    PRIMARY_DARK,
    PRIMARY_LIGHT,
    SUCCESS_LIGHT,
    WARNING_LIGHT,
    DANGER_LIGHT,
    STYLES,
)


# ============================================================
# GENERIC HELPERS
# ============================================================

def _section_heading(title: Any) -> list:
    """Render a major section heading."""
    title = _clean_text(title)

    if not title:
        return []

    return [
        Spacer(1, 8),
        Paragraph(title, STYLES["section"]),
        Spacer(1, 5),
    ]


def _paragraph_text(
    value: Any,
    style_name: str = "body",
) -> list:
    """Convert text/list content into ReportLab paragraphs."""
    if value is None:
        return []

    result = []

    if isinstance(value, str):
        text = _clean_text(value)

        if text:
            result.append(
                Paragraph(
                    text,
                    STYLES[style_name],
                )
            )

        return result

    if isinstance(value, (list, tuple)):
        for item in value:
            if isinstance(item, dict):
                text = (
                    item.get("description")
                    or item.get("text")
                    or item.get("content")
                    or item.get("name")
                    or ""
                )
            else:
                text = str(item)

            text = _clean_text(text)

            if text:
                result.append(
                    Paragraph(
                        text,
                        STYLES[style_name],
                    )
                )

        return result

    text = _clean_text(value)

    if text:
        result.append(
            Paragraph(
                text,
                STYLES[style_name],
            )
        )

    return result


def _bullet_items(items: Any) -> list:
    """Render a list of bullet points."""
    if not items:
        return []

    result = []

    for item in _as_list(items):
        if isinstance(item, dict):
            text = (
                item.get("description")
                or item.get("text")
                or item.get("content")
                or item.get("name")
                or ""
            )
        else:
            text = str(item)

        text = _clean_text(text)

        if not text:
            continue

        result.append(
            Paragraph(
                f"• {text}",
                STYLES["bullet"],
            )
        )

    return result


def _section_box(
    title: str,
    content: Any,
    background=BACKGROUND,
    border_color=BORDER,
) -> list:
    """Render a titled shaded information box."""
    title = _clean_text(title)

    flowables = []

    if title:
        flowables.append(
            Paragraph(
                title,
                STYLES["subsection"],
            )
        )
        flowables.append(
            Spacer(1, 2)
        )

    # If content is already a list of Flowables, keep it.
    if isinstance(content, list) and content:
        if all(
            not isinstance(item, (str, int, float))
            for item in content
        ):
            flowables.extend(content)
        else:
            flowables.extend(
                _paragraph_text(
                    content,
                    "body",
                )
            )
    else:
        flowables.extend(
            _paragraph_text(
                content,
                "body",
            )
        )

    if not flowables:
        return []

    table = Table(
        [[flowables]],
        colWidths=[CONTENT_WIDTH],
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    background,
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.6,
                    border_color,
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
                    7,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
            ]
        )
    )

    return [
        table,
        Spacer(1, 8),
    ]


def _first_text(
    data: dict[str, Any],
    *keys: str,
) -> str:
    """Return the first non-empty text value."""
    for key in keys:
        value = data.get(key)

        if value is None:
            continue

        text = _clean_text(value)

        if text:
            return text

    return ""


# ============================================================
# INTRODUCTION
# ============================================================

def _render_intro(
    tutorial: dict[str, Any],
) -> list:
    """Render tutorial title, introduction and learning metadata."""
    story = []

    title = _first_text(
        tutorial,
        "title",
        "topic",
        "name",
    )

    subtitle = _first_text(
        tutorial,
        "subtitle",
        "tagline",
    )

    introduction = _first_text(
        tutorial,
        "introduction",
        "intro",
        "overview",
        "description",
    )

    objectives = (
        tutorial.get("learning_objectives")
        or tutorial.get("objectives")
        or tutorial.get("learning_goals")
    )

    prerequisites = (
        tutorial.get("prerequisites")
        or tutorial.get("requirements")
    )

    audience = (
        tutorial.get("target_audience")
        or tutorial.get("audience")
        or tutorial.get("who_should_learn")
    )

    if title:
        story.append(
            Paragraph(
                title,
                STYLES["title"],
            )
        )

    if subtitle:
        story.append(
            Paragraph(
                subtitle,
                STYLES["subtitle"],
            )
        )

    if title or subtitle:
        story.append(
            Spacer(1, 8)
        )

    if introduction:
        story.append(
            Paragraph(
                introduction,
                STYLES["intro"],
            )
        )

    if objectives:
        story.extend(
            _section_box(
                "Learning Objectives",
                _bullet_items(objectives),
                background=PRIMARY_LIGHT,
                border_color=PRIMARY,
            )
        )

    if prerequisites:
        story.extend(
            _section_box(
                "Prerequisites",
                _bullet_items(prerequisites),
                background=BACKGROUND,
                border_color=BORDER,
            )
        )

    if audience:
        story.extend(
            _section_box(
                "Target Audience",
                audience,
                background=BACKGROUND,
                border_color=BORDER,
            )
        )

    return story


# ============================================================
# USE CASES
# ============================================================

def _render_use_cases(
    tutorial: dict[str, Any],
) -> list:
    """Render real-world use cases."""
    use_cases = (
        tutorial.get("use_cases")
        or tutorial.get("applications")
        or tutorial.get("real_world_uses")
    )

    if not use_cases:
        return []

    story = []

    story.extend(
        _section_heading(
            "Real-World Use Cases"
        )
    )

    if isinstance(use_cases, dict):
        for name, description in use_cases.items():
            name = _clean_text(name)
            description = _clean_text(description)

            if not name and not description:
                continue

            if name and description:
                text = (
                    f"<b>{name}:</b> "
                    f"{description}"
                )
            else:
                text = name or description

            story.append(
                Paragraph(
                    text,
                    STYLES["body"],
                )
            )

    elif isinstance(use_cases, list):
        story.extend(
            _bullet_items(use_cases)
        )

    else:
        story.extend(
            _paragraph_text(
                use_cases,
                "body",
            )
        )

    return story


# ============================================================
# ADVANTAGES
# ============================================================

def _render_advantages(
    tutorial: dict[str, Any],
) -> list:
    """Render advantages/benefits."""
    advantages = (
        tutorial.get("advantages")
        or tutorial.get("benefits")
        or tutorial.get("pros")
    )

    if not advantages:
        return []

    story = []

    story.extend(
        _section_heading(
            "Advantages"
        )
    )

    story.extend(
        _section_box(
            "Key Benefits",
            _bullet_items(advantages),
            background=SUCCESS_LIGHT,
            border_color=colors.HexColor("#15803D"),
        )
    )

    return story


# ============================================================
# LIMITATIONS
# ============================================================

def _render_limitations(
    tutorial: dict[str, Any],
) -> list:
    """Render limitations/challenges."""
    limitations = (
        tutorial.get("limitations")
        or tutorial.get("disadvantages")
        or tutorial.get("cons")
        or tutorial.get("challenges")
    )

    if not limitations:
        return []

    story = []

    story.extend(
        _section_heading(
            "Limitations"
        )
    )

    story.extend(
        _section_box(
            "Important Limitations",
            _bullet_items(limitations),
            background=DANGER_LIGHT,
            border_color=colors.HexColor("#B91C1C"),
        )
    )

    return story


# ============================================================
# COMPARISON
# ============================================================

def _comparison_table(
    comparison: Any,
) -> list:
    """Render comparison data as a table."""
    if not comparison:
        return []

    rows = []

    # --------------------------------------------------------
    # Dictionary of dictionaries
    # --------------------------------------------------------

    if isinstance(comparison, dict):

        if all(
            isinstance(value, dict)
            for value in comparison.values()
        ):
            entities = list(
                comparison.keys()
            )

            features = []

            for entity in entities:
                for feature in comparison[
                    entity
                ].keys():
                    if feature not in features:
                        features.append(feature)

            rows.append(
                ["Feature"] + [
                    _clean_text(entity)
                    for entity in entities
                ]
            )

            for feature in features:
                row = [
                    _clean_text(feature)
                ]

                for entity in entities:
                    value = comparison[
                        entity
                    ].get(feature, "")

                    row.append(
                        _clean_text(value)
                    )

                rows.append(row)

        else:
            rows.append(
                ["Feature", "Details"]
            )

            for key, value in comparison.items():
                rows.append(
                    [
                        _clean_text(key),
                        _clean_text(value),
                    ]
                )

    # --------------------------------------------------------
    # List
    # --------------------------------------------------------

    elif isinstance(comparison, list):

        for item in comparison:

            if isinstance(item, dict):

                keys = list(
                    item.keys()
                )

                if not rows:
                    rows.append(
                        [
                            _clean_text(key)
                            for key in keys
                        ]
                    )

                rows.append(
                    [
                        _clean_text(
                            item.get(
                                key,
                                "",
                            )
                        )
                        for key in keys
                    ]
                )

            elif isinstance(
                item,
                (list, tuple),
            ):
                rows.append(
                    [
                        _clean_text(value)
                        for value in item
                    ]
                )

    if len(rows) < 2:
        return []

    table = Table(
        rows,
        repeatRows=1,
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    PRIMARY,
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8.5,
                ),
                (
                    "LEADING",
                    (0, 0),
                    (-1, -1),
                    11,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    BORDER,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        BACKGROUND,
                    ],
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        )
    )

    return [
        table,
        Spacer(1, 10),
    ]


def _render_comparison(
    tutorial: dict[str, Any],
) -> list:
    """Render comparison section."""
    comparison = (
        tutorial.get("comparison")
        or tutorial.get("comparisons")
        or tutorial.get("model_comparison")
    )

    if not comparison:
        return []

    story = []

    story.extend(
        _section_heading(
            "Comparison"
        )
    )

    story.extend(
        _comparison_table(
            comparison
        )
    )

    return story


# ============================================================
# SUMMARY
# ============================================================

def _render_summary(
    tutorial: dict[str, Any],
) -> list:
    """Render tutorial summary."""
    summary = (
        tutorial.get("summary")
        or tutorial.get("key_takeaways")
        or tutorial.get("conclusion")
    )

    if not summary:
        return []

    story = []

    story.extend(
        _section_heading(
            "Summary"
        )
    )

    if isinstance(
        summary,
        (list, tuple),
    ):
        story.extend(
            _section_box(
                "Key Takeaways",
                _bullet_items(summary),
                background=PRIMARY_LIGHT,
                border_color=PRIMARY,
            )
        )

    elif isinstance(
        summary,
        dict,
    ):
        content = []

        for key, value in summary.items():
            key = _clean_text(key)
            value = _clean_text(value)

            if key and value:
                content.append(
                    Paragraph(
                        f"<b>{key}:</b> "
                        f"{value}",
                        STYLES["body"],
                    )
                )

        if content:
            story.extend(
                _section_box(
                    "Key Takeaways",
                    content,
                    background=PRIMARY_LIGHT,
                    border_color=PRIMARY,
                )
            )

    else:
        story.extend(
            _section_box(
                "Key Takeaways",
                summary,
                background=PRIMARY_LIGHT,
                border_color=PRIMARY,
            )
        )

    return story


# ============================================================
# COMBINED SECTION RENDERER
# ============================================================

def render_sections(
    tutorial: dict[str, Any],
) -> list:
    """Render all non-step tutorial sections."""
    story = []

    story.extend(
        _render_intro(tutorial)
    )

    story.extend(
        _render_comparison(tutorial)
    )

    story.extend(
        _render_use_cases(tutorial)
    )

    story.extend(
        _render_advantages(tutorial)
    )

    story.extend(
        _render_limitations(tutorial)
    )

    story.extend(
        _render_summary(tutorial)
    )

    return story


__all__ = [
    "_render_intro",
    "_render_use_cases",
    "_render_advantages",
    "_render_limitations",
    "_render_comparison",
    "_render_summary",
    "render_sections",
]
