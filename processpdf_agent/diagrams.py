"""
FIX (priority #3): the original notebook hand-wrote matplotlib code for five
specific CrewAI diagrams (step_01_crewai_orchestrator.png, etc). That does
not generalise to any other topic.

Here, the LLM is asked for a small generic {nodes, edges} spec, and a single
generic renderer lays it out and draws it — works for any topic, any node
count, with a documented, safe fallback if the LLM output can't be parsed.
"""

import logging
import math
from pathlib import Path
from typing import Any, Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from .utils import extract_json

logger = logging.getLogger(__name__)

DIAGRAM_SPEC_PROMPT = """You are a diagram-specification assistant.

Produce a SMALL, GENERIC diagram spec (3-6 nodes) for this visual:

TITLE: {title}
DESCRIPTION: {description}
PURPOSE: {purpose}

Return ONLY valid JSON in this exact shape:
{{
    "nodes": [{{"id": "n1", "label": "short label"}}, ...],
    "edges": [{{"from": "n1", "to": "n2"}}, ...]
}}

Rules:
- 3 to 6 nodes maximum.
- Labels must be short (under 4 words).
- Only reference node ids that exist in "nodes".
- No commentary, no markdown fences, JSON only.
"""


def get_diagram_spec(gemini_invoke, title: str, description: str, purpose: str) -> Dict[str, Any]:
    try:
        raw = gemini_invoke(
            DIAGRAM_SPEC_PROMPT.format(title=title, description=description, purpose=purpose)
        )
        spec = extract_json(raw)
        if not spec.get("nodes"):
            raise ValueError("empty node list")
        return spec
    except Exception as e:
        logger.warning("Diagram spec generation failed (%s) — using fallback single-box spec.", e)
        return {"nodes": [{"id": "n1", "label": title[:40] or "Concept"}], "edges": []}


def render_diagram(spec: Dict[str, Any], title: str, output_path: Path) -> str:
    """Generic auto-layout: nodes arranged evenly on a circle, edges drawn as
    arrows between them. Works for any node/edge count without topic-specific
    logic."""
    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    n = max(len(nodes), 1)

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    ax.axis("off")

    positions = {}
    radius = 0.9
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        positions[node["id"]] = (x, y)

    for edge in edges:
        src = positions.get(edge.get("from"))
        dst = positions.get(edge.get("to"))
        if src and dst:
            ax.annotate(
                "",
                xy=dst,
                xytext=src,
                arrowprops=dict(arrowstyle="->", linewidth=1.4, color="#444444"),
            )

    for node in nodes:
        x, y = positions[node["id"]]
        box = FancyBboxPatch(
            (x - 0.32, y - 0.14),
            0.64,
            0.28,
            boxstyle="round,pad=0.03",
            linewidth=1.5,
            edgecolor="#2b2b2b",
            facecolor="#eef3ff",
        )
        ax.add_patch(box)
        ax.text(x, y, node.get("label", ""), ha="center", va="center", fontsize=10, wrap=True)

    ax.set_title(title, fontsize=14, fontweight="bold")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return str(output_path)
