"""
ProcessPDF Visual Planner

Selects an educational visual type for each tutorial step.
"""

from __future__ import annotations

from typing import Any


def _text(value: Any) -> str:
    """Convert a value into searchable text."""

    if value is None:
        return ""

    if isinstance(value, list):
        return " ".join(_text(item) for item in value)

    if isinstance(value, dict):
        return " ".join(
            f"{_text(key)} {_text(val)}"
            for key, val in value.items()
        )

    return str(value)


def _score(text: str, keywords: list[str]) -> int:
    """Calculate how strongly a rule matches the text."""

    text = text.lower()

    return sum(
        1
        for keyword in keywords
        if keyword.lower() in text
    )


def _choose_visual_type(
    step: dict[str, Any],
    topic: str = "",
) -> str:
    """
    Select the most appropriate visual for a tutorial step.

    The step content is more important than the overall topic.
    This prevents every Cloud Computing step from receiving
    the same cloud architecture diagram.
    """

    title = _text(step.get("title"))
    explanation = _text(step.get("explanation"))
    key_points = _text(step.get("key_points"))
    example = _text(step.get("example"))
    formula = _text(step.get("formula"))

    step_text = " ".join(
        [
            title,
            explanation,
            key_points,
            example,
            formula,
        ]
    ).lower()

    topic_text = _text(topic).lower()

    rules = [
        (
            "service_models",
            [
                "iaas",
                "paas",
                "saas",
                "infrastructure as a service",
                "platform as a service",
                "software as a service",
                "service model",
                "service models",
            ],
        ),
        (
            "deployment_models",
            [
                "public cloud",
                "private cloud",
                "hybrid cloud",
                "community cloud",
                "deployment model",
                "deployment models",
            ],
        ),
        (
            "cloud_architecture",
            [
                "cloud architecture",
                "architecture components",
                "cloud infrastructure",
                "data center",
                "data centre",
                "cloud components",
            ],
        ),
        (
            "virtualization",
            [
                "virtualization",
                "virtualisation",
                "hypervisor",
                "virtual machine",
                "virtual machines",
                "virtual machine monitor",
            ],
        ),
        (
            "security",
            [
                "cloud security",
                "security",
                "authentication",
                "authorization",
                "encryption",
                "firewall",
                "privacy",
                "cybersecurity",
                "access control",
            ],
        ),
        (
            "comparison",
            [
                "comparison",
                "compare",
                "difference between",
                "versus",
                " vs ",
            ],
        ),
        (
            "formula",
            [
                "formula",
                "equation",
                "mathematical",
                "calculation",
            ],
        ),
        (
            "code",
            [
                "python code",
                "code example",
                "programming",
                "implementation",
                "code",
            ],
        ),
        (
            "algorithm",
            [
                "algorithm",
                "procedure",
                "iteration",
                "step 1",
                "step 2",
            ],
        ),
        (
            "flowchart",
            [
                "workflow",
                "process flow",
                "pipeline",
                "sequence",
            ],
        ),
    ]

    best_type = "concept"
    best_score = 0

    for visual_type, keywords in rules:

        score = _score(step_text, keywords)

        if score > best_score:
            best_score = score
            best_type = visual_type

    # Topic-level fallback only when the step itself
    # does not provide enough information.
    if best_score == 0:

        if "cloud computing" in topic_text:
            best_type = "cloud_architecture"

        elif "machine learning" in topic_text:
            best_type = "concept"

        elif "reinforcement learning" in topic_text:
            best_type = "concept"

        else:
            best_type = "concept"

    return best_type


def create_visual_plan(
    tutorial: dict[str, Any],
) -> dict[str, Any]:
    """
    Create a visual plan from tutorial JSON.

    Expected structure:

        {
            "topic": "Cloud Computing",
            "steps": [
                {
                    "title": "...",
                    "explanation": "...",
                    "key_points": [...]
                }
            ]
        }
    """

    topic = _text(tutorial.get("topic"))

    steps = tutorial.get("steps", [])

    if not isinstance(steps, list):
        steps = []

    visuals: list[dict[str, Any]] = []

    for index, step in enumerate(steps, start=1):

        if not isinstance(step, dict):
            continue

        visual_type = _choose_visual_type(
            step=step,
            topic=topic,
        )

        visuals.append(
            {
                "step_number": index,
                "visual_type": visual_type,
                "title": (
                    _text(step.get("title"))
                    or f"Step {index}"
                ),
            }
        )

    return {
        "topic": topic,
        "visuals": visuals,
    }