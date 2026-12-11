"""
ProcessPDF AI
PDF Builder

Responsibilities:
- Build educational PDFs using ReportLab
- Render step-by-step tutorials
- Insert educational vector diagrams
- Dynamically choose visual types from visual_plan
- Display a verified source link under every tutorial step
- Preserve examples, formulas, code, tips and common mistakes
- Add final Sources & References
- Clean common text artifacts such as "■"
- Support general technical topics, not only Reinforcement Learning
"""

from __future__ import annotations

import html
import logging
import os
import re
from typing import Any

from reportlab.graphics.shapes import (
    Circle,
    Drawing,
    Line,
    Polygon,
    Rect,
    String,
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)

logger = logging.getLogger(__name__)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

PAGE_WIDTH, PAGE_HEIGHT = A4

MARGIN_LEFT = 18 * mm
MARGIN_RIGHT = 18 * mm
MARGIN_TOP = 18 * mm
MARGIN_BOTTOM = 18 * mm

CONTENT_WIDTH = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT


# ============================================================
# COLORS
# ============================================================

PRIMARY = colors.HexColor("#2563EB")
SECONDARY = colors.HexColor("#0D9488")
ACCENT = colors.HexColor("#D97706")
PURPLE = colors.HexColor("#7C3AED")
DANGER = colors.HexColor("#DC2626")

DARK = colors.HexColor("#1F2937")
TEXT = colors.HexColor("#374151")
MUTED = colors.HexColor("#6B7280")
LIGHT = colors.HexColor("#F3F4F6")
LIGHT_BLUE = colors.HexColor("#EFF6FF")
LIGHT_GREEN = colors.HexColor("#ECFDF5")
LIGHT_AMBER = colors.HexColor("#FFFBEB")
LIGHT_PURPLE = colors.HexColor("#F5F3FF")
WHITE = colors.white


# ============================================================
# TEXT CLEANING
# ============================================================

def _clean(text: Any) -> str:
    """
    Clean text before rendering.

    Handles common artifacts produced by LLM output,
    PDF extraction, Unicode punctuation and whitespace.
    """

    if text is None:
        return ""

    text = str(text)

    # Zero-width characters
    text = text.replace("\u200b", "")
    text = text.replace("\u200c", "")
    text = text.replace("\u200d", "")
    text = text.replace("\ufeff", "")

    # Common extraction artifact
    text = text.replace("■", "-")
    text = text.replace("�", "")

    # Normalize dash characters
    text = text.replace("–", "-")
    text = text.replace("—", "-")
    text = text.replace("-", "-")
    text = text.replace("−", "-")

    # Normalize non-breaking spaces
    text = text.replace("\xa0", " ")

    # Avoid excessive whitespace
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def _escape(text: Any) -> str:
    """
    Escape text for ReportLab Paragraph XML.
    """

    return html.escape(
        _clean(text),
        quote=False,
    )


def _safe_url(url: Any) -> str:
    """
    Accept only HTTP/HTTPS URLs.
    """

    if not url:
        return ""

    url = str(url).strip()

    if not (
        url.startswith("http://")
        or url.startswith("https://")
    ):
        return ""

    return url


def _paragraph(
    text: Any,
    style: ParagraphStyle,
) -> Paragraph:
    """
    Create a safe ReportLab paragraph.
    """

    cleaned = _clean(text)

    if not cleaned:
        return Paragraph("", style)

    escaped = _escape(cleaned)
    escaped = escaped.replace("\n", "<br/>")

    return Paragraph(
        escaped,
        style,
    )


# ============================================================
# GENERIC LIST HELPERS
# ============================================================

def _as_list(value: Any) -> list[Any]:
    """
    Convert arbitrary values into a list.
    """

    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, tuple):
        return list(value)

    if isinstance(value, str):
        text = value.strip()

        if not text:
            return []

        return [text]

    return [value]


def _clean_list(value: Any) -> list[str]:
    """
    Convert a value into a clean list of strings.
    """

    cleaned = []

    for item in _as_list(value):

        if isinstance(item, dict):

            # Useful when examples/questions arrive as objects
            text = (
                item.get("text")
                or item.get("description")
                or item.get("content")
                or item.get("question")
                or ""
            )

        else:
            text = item

        text = _clean(text)

        if text:
            cleaned.append(text)

    return cleaned


# ============================================================
# VECTOR VISUAL HELPERS
# ============================================================

def _draw_box(
    drawing: Drawing,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    fill_color=PRIMARY,
    stroke_color=PRIMARY,
    text_color=WHITE,
    font_size: int = 9,
):
    """
    Draw a rounded educational box.
    """

    drawing.add(
        Rect(
            x,
            y,
            width,
            height,
            rx=7,
            ry=7,
            fillColor=fill_color,
            strokeColor=stroke_color,
            strokeWidth=1,
        )
    )

    label = _clean(text)

    # Keep labels short enough for vector drawings.
    if len(label) > 28:
        label = label[:25] + "..."

    drawing.add(
        String(
            x + width / 2,
            y + height / 2 - font_size / 3,
            label,
            textAnchor="middle",
            fillColor=text_color,
            fontSize=font_size,
            fontName="Helvetica-Bold",
        )
    )


def _draw_arrow_right(
    drawing: Drawing,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color=DARK,
):
    """
    Draw right-pointing arrow.
    """

    drawing.add(
        Line(
            x1,
            y1,
            x2,
            y2,
            strokeColor=color,
            strokeWidth=1.7,
        )
    )

    size = 6

    drawing.add(
        Polygon(
            [
                x2,
                y2,
                x2 - size,
                y2 + size / 2,
                x2 - size,
                y2 - size / 2,
            ],
            fillColor=color,
            strokeColor=color,
        )
    )


def _draw_arrow_down(
    drawing: Drawing,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color=DARK,
):
    """
    Draw downward arrow.
    """

    drawing.add(
        Line(
            x1,
            y1,
            x2,
            y2,
            strokeColor=color,
            strokeWidth=1.7,
        )
    )

    size = 6

    drawing.add(
        Polygon(
            [
                x2,
                y2,
                x2 - size / 2,
                y2 + size,
                x2 + size / 2,
                y2 + size,
            ],
            fillColor=color,
            strokeColor=color,
        )
    )


def _draw_arrow_left(
    drawing: Drawing,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color=DARK,
):
    """
    Draw left-pointing arrow.
    """

    drawing.add(
        Line(
            x1,
            y1,
            x2,
            y2,
            strokeColor=color,
            strokeWidth=1.7,
        )
    )

    size = 6

    drawing.add(
        Polygon(
            [
                x2,
                y2,
                x2 + size,
                y2 + size / 2,
                x2 + size,
                y2 - size / 2,
            ],
            fillColor=color,
            strokeColor=color,
        )
    )


def _draw_label(
    drawing: Drawing,
    x: float,
    y: float,
    text: str,
    font_size: int = 8,
    color=DARK,
):
    """
    Draw centered text.
    """

    label = _clean(text)

    if len(label) > 34:
        label = label[:31] + "..."

    drawing.add(
        String(
            x,
            y,
            label,
            textAnchor="middle",
            fillColor=color,
            fontSize=font_size,
            fontName="Helvetica",
        )
    )


# ============================================================
# VISUAL 1
# REINFORCEMENT LEARNING LOOP
# ============================================================

def _draw_rl_loop(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Agent -> Environment -> State/Reward loop.
    """

    cx = width / 2
    cy = height / 2

    box_w = 105
    box_h = 42

    agent_x = cx - 145
    env_x = cx + 40

    _draw_box(
        drawing,
        agent_x,
        cy - box_h / 2,
        box_w,
        box_h,
        "Agent",
        PRIMARY,
        PRIMARY,
        font_size=10,
    )

    _draw_box(
        drawing,
        env_x,
        cy - box_h / 2,
        box_w,
        box_h,
        "Environment",
        SECONDARY,
        SECONDARY,
        font_size=9,
    )

    _draw_arrow_right(
        drawing,
        agent_x + box_w,
        cy + 10,
        env_x,
        cy + 10,
    )

    _draw_label(
        drawing,
        cx,
        cy + 25,
        "Action",
        8,
    )

    _draw_arrow_left(
        drawing,
        env_x,
        cy - 10,
        agent_x + box_w,
        cy - 10,
    )

    _draw_label(
        drawing,
        cx,
        cy - 34,
        "State + Reward",
        8,
    )


# ============================================================
# VISUAL 2
# MARKOV DECISION PROCESS
# ============================================================

def _draw_mdp(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Simple state -> action -> next state diagram.
    """

    cy = height / 2

    xs = [
        width * 0.16,
        width * 0.50,
        width * 0.84,
    ]

    labels = [
        "State S",
        "Action A",
        "Next State S'",
    ]

    fills = [
        SECONDARY,
        PRIMARY,
        PURPLE,
    ]

    for x, label, fill in zip(
        xs,
        labels,
        fills,
    ):
        drawing.add(
            Circle(
                x,
                cy,
                28,
                fillColor=fill,
                strokeColor=fill,
            )
        )

        _draw_label(
            drawing,
            x,
            cy - 4,
            label,
            8,
            WHITE,
        )

    _draw_arrow_right(
        drawing,
        xs[0] + 28,
        cy,
        xs[1] - 28,
        cy,
    )

    _draw_arrow_right(
        drawing,
        xs[1] + 28,
        cy,
        xs[2] - 28,
        cy,
    )

    _draw_label(
        drawing,
        width * 0.33,
        cy + 22,
        "choose",
        7,
    )

    _draw_label(
        drawing,
        width * 0.67,
        cy + 22,
        "transition",
        7,
    )


# ============================================================
# VISUAL 3
# MODEL COMPARISON
# ============================================================

def _draw_model_comparison(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Model-based vs model-free comparison.
    """

    gap = 25
    box_w = (width - gap * 3) / 2
    box_h = 92

    left_x = gap
    right_x = width - gap - box_w
    y = height / 2 - box_h / 2

    _draw_box(
        drawing,
        left_x,
        y,
        box_w,
        box_h,
        "Model-Based",
        PRIMARY,
        PRIMARY,
        font_size=11,
    )

    _draw_box(
        drawing,
        right_x,
        y,
        box_w,
        box_h,
        "Model-Free",
        SECONDARY,
        SECONDARY,
        font_size=11,
    )

    _draw_label(
        drawing,
        left_x + box_w / 2,
        y + 30,
        "Uses transition model",
        8,
        WHITE,
    )

    _draw_label(
        drawing,
        right_x + box_w / 2,
        y + 30,
        "Learns from experience",
        8,
        WHITE,
    )


# ============================================================
# VISUAL 4
# Q-LEARNING
# ============================================================

def _draw_q_learning(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Q-learning update workflow.
    """

    labels = [
        "State",
        "Action",
        "Reward",
        "Next State",
        "Update Q",
    ]

    box_w = 75
    box_h = 38
    gap = 8

    total_width = (
        len(labels) * box_w
        + (len(labels) - 1) * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    fills = [
        PRIMARY,
        PURPLE,
        ACCENT,
        SECONDARY,
        PRIMARY,
    ]

    positions = []

    for index, label in enumerate(labels):

        x = start_x + index * (
            box_w + gap
        )

        positions.append(x)

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fills[index],
            fills[index],
            font_size=8,
        )

    for index in range(
        len(positions) - 1
    ):
        _draw_arrow_right(
            drawing,
            positions[index] + box_w,
            y + box_h / 2,
            positions[index + 1],
            y + box_h / 2,
        )


# ============================================================
# VISUAL 5
# POLICY GRADIENT
# ============================================================

def _draw_policy_gradient(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Policy gradient workflow.
    """

    labels = [
        "State",
        "Policy",
        "Action",
        "Reward / Return",
        "Update Policy",
    ]

    box_w = 82
    box_h = 36
    gap = 7

    total_width = (
        len(labels) * box_w
        + (len(labels) - 1) * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    fills = [
        PRIMARY,
        PURPLE,
        SECONDARY,
        ACCENT,
        PRIMARY,
    ]

    positions = []

    for index, label in enumerate(labels):

        x = start_x + index * (
            box_w + gap
        )

        positions.append(x)

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fills[index],
            fills[index],
            font_size=7.5,
        )

    for index in range(
        len(positions) - 1
    ):
        _draw_arrow_right(
            drawing,
            positions[index] + box_w,
            y + box_h / 2,
            positions[index + 1],
            y + box_h / 2,
        )


# ============================================================
# VISUAL 6
# ACTOR CRITIC
# ============================================================

def _draw_actor_critic(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Actor-Critic architecture.
    """

    box_w = 135
    box_h = 42

    environment_x = (
        width / 2 - box_w / 2
    )
    environment_y = height - 58

    actor_x = 35
    actor_y = 18

    critic_x = width - 35 - box_w
    critic_y = 18

    _draw_box(
        drawing,
        environment_x,
        environment_y,
        box_w,
        box_h,
        "Environment",
        ACCENT,
        ACCENT,
        font_size=10,
    )

    _draw_box(
        drawing,
        actor_x,
        actor_y,
        box_w,
        box_h,
        "Actor - Policy",
        PRIMARY,
        PRIMARY,
        font_size=9,
    )

    _draw_box(
        drawing,
        critic_x,
        critic_y,
        box_w,
        box_h,
        "Critic - Value",
        SECONDARY,
        SECONDARY,
        font_size=9,
    )

    _draw_arrow_down(
        drawing,
        environment_x + 42,
        environment_y,
        actor_x + box_w / 2,
        actor_y + box_h,
    )

    _draw_arrow_down(
        drawing,
        environment_x + box_w - 42,
        environment_y,
        critic_x + box_w / 2,
        critic_y + box_h,
    )


# ============================================================
# VISUAL 7
# PROJECT FLOW
# ============================================================

def _draw_project_flow(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Generic project workflow.
    """

    labels = [
        "Input",
        "Process",
        "Train / Build",
        "Evaluate",
    ]

    box_w = 88
    box_h = 42
    gap = 12

    total_width = (
        len(labels) * box_w
        + (len(labels) - 1) * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    fills = [
        PRIMARY,
        SECONDARY,
        PURPLE,
        ACCENT,
    ]

    positions = []

    for index, label in enumerate(labels):

        x = start_x + index * (
            box_w + gap
        )

        positions.append(x)

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fills[index],
            fills[index],
            font_size=8,
        )

    for index in range(
        len(positions) - 1
    ):
        _draw_arrow_right(
            drawing,
            positions[index] + box_w,
            y + box_h / 2,
            positions[index + 1],
            y + box_h / 2,
        )


# ============================================================
# VISUAL 8
# CLOUD ARCHITECTURE
# ============================================================

def _draw_cloud_architecture(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Generic cloud computing architecture.

    User -> Internet -> Cloud -> Services -> Data
    """

    center_y = height / 2

    box_w = 82
    box_h = 42

    x_user = 15
    x_internet = 112
    x_cloud = 209
    x_services = 306

    _draw_box(
        drawing,
        x_user,
        center_y - box_h / 2,
        box_w,
        box_h,
        "User",
        PRIMARY,
        PRIMARY,
        font_size=9,
    )

    _draw_box(
        drawing,
        x_internet,
        center_y - box_h / 2,
        box_w,
        box_h,
        "Internet",
        SECONDARY,
        SECONDARY,
        font_size=8,
    )

    # Cloud boundary
    drawing.add(
        Rect(
            x_cloud - 8,
            center_y - 55,
            190,
            110,
            rx=18,
            ry=18,
            fillColor=LIGHT_BLUE,
            strokeColor=PRIMARY,
            strokeWidth=1.5,
        )
    )

    _draw_label(
        drawing,
        x_cloud + 91,
        center_y + 38,
        "Cloud",
        10,
        PRIMARY,
    )

    _draw_box(
        drawing,
        x_cloud + 10,
        center_y - 38,
        78,
        35,
        "Compute",
        PRIMARY,
        PRIMARY,
        font_size=8,
    )

    _draw_box(
        drawing,
        x_cloud + 105,
        center_y - 38,
        70,
        35,
        "Storage",
        SECONDARY,
        SECONDARY,
        font_size=8,
    )

    _draw_box(
        drawing,
        x_services,
        center_y - box_h / 2,
        box_w,
        box_h,
        "Application",
        PURPLE,
        PURPLE,
        font_size=8,
    )

    _draw_arrow_right(
        drawing,
        x_user + box_w,
        center_y,
        x_internet,
        center_y,
    )

    _draw_arrow_right(
        drawing,
        x_internet + box_w,
        center_y,
        x_cloud,
        center_y,
    )

    _draw_arrow_right(
        drawing,
        x_cloud + 190,
        center_y,
        x_services,
        center_y,
    )


# ============================================================
# VISUAL 9
# SERVICE MODELS
# ============================================================

def _draw_service_models(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    IaaS vs PaaS vs SaaS.
    """

    labels = [
        "IaaS",
        "PaaS",
        "SaaS",
    ]

    descriptions = [
        "Infrastructure",
        "Platform",
        "Software",
    ]

    fills = [
        PRIMARY,
        SECONDARY,
        PURPLE,
    ]

    box_w = 105
    box_h = 72
    gap = 18

    total_width = (
        len(labels) * box_w
        + 2 * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    for index in range(3):

        x = start_x + index * (
            box_w + gap
        )

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            labels[index],
            fills[index],
            fills[index],
            font_size=12,
        )

        _draw_label(
            drawing,
            x + box_w / 2,
            y + 20,
            descriptions[index],
            8,
            WHITE,
        )


# ============================================================
# VISUAL 10
# DEPLOYMENT MODELS
# ============================================================

def _draw_deployment_models(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Public, private, hybrid and community cloud.
    """

    labels = [
        "Public",
        "Private",
        "Hybrid",
        "Community",
    ]

    fills = [
        PRIMARY,
        SECONDARY,
        PURPLE,
        ACCENT,
    ]

    box_w = 82
    box_h = 55
    gap = 10

    total_width = (
        4 * box_w
        + 3 * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    for index, label in enumerate(labels):

        x = start_x + index * (
            box_w + gap
        )

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fills[index],
            fills[index],
            font_size=8,
        )


# ============================================================
# VISUAL 11
# VIRTUALIZATION
# ============================================================

def _draw_virtualization(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Hardware -> Hypervisor -> Virtual Machines.
    """

    center = width / 2

    hardware_w = 180
    hardware_h = 32

    hypervisor_w = 180
    hypervisor_h = 32

    vm_w = 72
    vm_h = 34

    hardware_y = 12
    hypervisor_y = 55
    vm_y = 105

    _draw_box(
        drawing,
        center - hardware_w / 2,
        hardware_y,
        hardware_w,
        hardware_h,
        "Physical Hardware",
        DARK,
        DARK,
        font_size=9,
    )

    _draw_box(
        drawing,
        center - hypervisor_w / 2,
        hypervisor_y,
        hypervisor_w,
        hypervisor_h,
        "Hypervisor",
        PRIMARY,
        PRIMARY,
        font_size=9,
    )

    vm_positions = [
        center - 115,
        center - 38,
        center + 39,
    ]

    vm_labels = [
        "VM 1",
        "VM 2",
        "VM 3",
    ]

    for x, label in zip(
        vm_positions,
        vm_labels,
    ):
        _draw_box(
            drawing,
            x,
            vm_y,
            vm_w,
            vm_h,
            label,
            SECONDARY,
            SECONDARY,
            font_size=8,
        )

    _draw_arrow_down(
        drawing,
        center,
        hardware_y + hardware_h,
        center,
        hypervisor_y,
    )

    for x in vm_positions:
        _draw_arrow_down(
            drawing,
            center,
            hypervisor_y + hypervisor_h,
            x + vm_w / 2,
            vm_y,
        )


# ============================================================
# VISUAL 12
# SECURITY
# ============================================================

def _draw_security(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Simple cloud security layers.
    """

    center = width / 2

    layers = [
        ("Identity", PRIMARY),
        ("Network", SECONDARY),
        ("Application", PURPLE),
        ("Data", ACCENT),
    ]

    box_w = 200
    box_h = 25
    gap = 6

    total_height = (
        len(layers) * box_h
        + (len(layers) - 1) * gap
    )

    start_y = (
        height - total_height
    ) / 2

    for index, (label, fill) in enumerate(
        layers
    ):

        y = start_y + index * (
            box_h + gap
        )

        _draw_box(
            drawing,
            center - box_w / 2,
            y,
            box_w,
            box_h,
            label,
            fill,
            fill,
            font_size=8,
        )


# ============================================================
# VISUAL 13
# COMPARISON
# ============================================================

def _draw_comparison(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Generic A vs B comparison diagram.
    """

    box_w = 155
    box_h = 85
    gap = 35

    left_x = (
        width - (2 * box_w + gap)
    ) / 2

    right_x = left_x + box_w + gap

    y = (
        height - box_h
    ) / 2

    _draw_box(
        drawing,
        left_x,
        y,
        box_w,
        box_h,
        "Option A",
        PRIMARY,
        PRIMARY,
        font_size=11,
    )

    _draw_box(
        drawing,
        right_x,
        y,
        box_w,
        box_h,
        "Option B",
        SECONDARY,
        SECONDARY,
        font_size=11,
    )

    _draw_label(
        drawing,
        left_x + box_w / 2,
        y + 25,
        "Characteristics",
        8,
        WHITE,
    )

    _draw_label(
        drawing,
        right_x + box_w / 2,
        y + 25,
        "Characteristics",
        8,
        WHITE,
    )


# ============================================================
# VISUAL 14
# ALGORITHM
# ============================================================

def _draw_algorithm(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Generic algorithm workflow.
    """

    labels = [
        "Input",
        "Initialize",
        "Process",
        "Check",
        "Output",
    ]

    box_w = 75
    box_h = 35
    gap = 7

    total_width = (
        len(labels) * box_w
        + (len(labels) - 1) * gap
    )

    start_x = (
        width - total_width
    ) / 2

    y = height / 2 - box_h / 2

    for index, label in enumerate(labels):

        x = start_x + index * (
            box_w + gap
        )

        fill = [
            PRIMARY,
            SECONDARY,
            PURPLE,
            ACCENT,
            DARK,
        ][index]

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fill,
            fill,
            font_size=7.5,
        )

        if index < len(labels) - 1:
            _draw_arrow_right(
                drawing,
                x + box_w,
                y + box_h / 2,
                x + box_w + gap,
                y + box_h / 2,
            )


# ============================================================
# VISUAL 15
# FORMULA
# ============================================================

def _draw_formula(
    drawing: Drawing,
    width: float,
    height: float,
    title: str = "",
):
    """
    Generic formula visualization.

    This deliberately avoids trying to parse arbitrary LaTeX.
    """

    box_w = min(
        390,
        width - 30,
    )

    box_h = 70

    x = (
        width - box_w
    ) / 2

    y = (
        height - box_h
    ) / 2

    _draw_box(
        drawing,
        x,
        y,
        box_w,
        box_h,
        title or "Key Formula",
        LIGHT_AMBER,
        ACCENT,
        DARK,
        font_size=12,
    )

    drawing.add(
        String(
            width / 2,
            y + 18,
            "Use the formula with the variables explained in the text.",
            textAnchor="middle",
            fillColor=MUTED,
            fontSize=7.5,
            fontName="Helvetica",
        )
    )


# ============================================================
# VISUAL 16
# CODE
# ============================================================

def _draw_code(
    drawing: Drawing,
    width: float,
    height: float,
    title: str = "",
):
    """
    Generic code workflow.
    """

    box_w = min(
        360,
        width - 40,
    )

    box_h = 88

    x = (
        width - box_w
    ) / 2

    y = (
        height - box_h
    ) / 2

    drawing.add(
        Rect(
            x,
            y,
            box_w,
            box_h,
            rx=6,
            ry=6,
            fillColor=LIGHT,
            strokeColor=DARK,
            strokeWidth=1,
        )
    )

    _draw_label(
        drawing,
        width / 2,
        y + box_h - 15,
        title or "Implementation",
        9,
        DARK,
    )

    lines = [
        "Input -> Process",
        "Apply logic / model",
        "Return output",
    ]

    for index, line in enumerate(lines):

        drawing.add(
            String(
                x + 15,
                y + box_h - 38 - index * 15,
                line,
                fillColor=TEXT,
                fontSize=8,
                fontName="Courier",
            )
        )


# ============================================================
# VISUAL 17
# FLOWCHART
# ============================================================

def _draw_flowchart(
    drawing: Drawing,
    width: float,
    height: float,
):
    """
    Generic decision/process flowchart.
    """

    center = width / 2

    box_w = 155
    box_h = 30

    x = center - box_w / 2

    ys = [
        height - 35,
        height - 82,
        height - 129,
    ]

    labels = [
        "Start / Input",
        "Process / Decision",
        "Result / Output",
    ]

    fills = [
        PRIMARY,
        SECONDARY,
        PURPLE,
    ]

    for y, label, fill in zip(
        ys,
        labels,
        fills,
    ):

        _draw_box(
            drawing,
            x,
            y,
            box_w,
            box_h,
            label,
            fill,
            fill,
            font_size=8,
        )

    for index in range(2):

        _draw_arrow_down(
            drawing,
            center,
            ys[index],
            center,
            ys[index + 1] + box_h,
        )


# ============================================================
# GENERIC CONCEPT
# ============================================================

def _draw_concept(
    drawing: Drawing,
    width: float,
    height: float,
    title: str = "",
):
    """
    Safe fallback visual.
    """

    box_w = min(
        260,
        width - 40,
    )

    box_h = 70

    x = (
        width - box_w
    ) / 2

    y = (
        height - box_h
    ) / 2

    _draw_box(
        drawing,
        x,
        y,
        box_w,
        box_h,
        _clean(title) or "Key Concept",
        PRIMARY,
        PRIMARY,
        font_size=10,
    )


# ============================================================
# VISUAL DISPATCHER
# ============================================================

def draw_visual(
    drawing: Drawing,
    visual_type: str,
    width: float,
    height: float,
    title: str = "",
):
    """
    Dispatch a visual type to its vector renderer.

    Supported visual types:

    Reinforcement Learning:
        rl_loop
        mdp
        model_comparison
        q_learning
        policy_gradient
        actor_critic
        project_flow

    General technical topics:
        flowchart
        cloud_architecture
        service_models
        deployment_models
        virtualization
        security
        comparison
        algorithm
        formula
        code
        concept
    """

    visual_type = _clean(
        visual_type
    ).lower()

    if visual_type == "rl_loop":
        _draw_rl_loop(
            drawing,
            width,
            height,
        )

    elif visual_type == "mdp":
        _draw_mdp(
            drawing,
            width,
            height,
        )

    elif visual_type == "model_comparison":
        _draw_model_comparison(
            drawing,
            width,
            height,
        )

    elif visual_type == "q_learning":
        _draw_q_learning(
            drawing,
            width,
            height,
        )

    elif visual_type == "policy_gradient":
        _draw_policy_gradient(
            drawing,
            width,
            height,
        )

    elif visual_type == "actor_critic":
        _draw_actor_critic(
            drawing,
            width,
            height,
        )

    elif visual_type == "project_flow":
        _draw_project_flow(
            drawing,
            width,
            height,
        )

    elif visual_type == "flowchart":
        _draw_flowchart(
            drawing,
            width,
            height,
        )

    elif visual_type == "cloud_architecture":
        _draw_cloud_architecture(
            drawing,
            width,
            height,
        )

    elif visual_type == "service_models":
        _draw_service_models(
            drawing,
            width,
            height,
        )

    elif visual_type == "deployment_models":
        _draw_deployment_models(
            drawing,
            width,
            height,
        )

    elif visual_type == "virtualization":
        _draw_virtualization(
            drawing,
            width,
            height,
        )

    elif visual_type == "security":
        _draw_security(
            drawing,
            width,
            height,
        )

    elif visual_type == "comparison":
        _draw_comparison(
            drawing,
            width,
            height,
        )

    elif visual_type == "algorithm":
        _draw_algorithm(
            drawing,
            width,
            height,
        )

    elif visual_type == "formula":
        _draw_formula(
            drawing,
            width,
            height,
            title,
        )

    elif visual_type == "code":
        _draw_code(
            drawing,
            width,
            height,
            title,
        )

    else:
        _draw_concept(
            drawing,
            width,
            height,
            title,
        )


# ============================================================
# VISUAL PLAN CONVERSION
# ============================================================

def _visual_mapping_from_plan(
    visual_plan: Any,
) -> dict[int, dict[str, Any]]:
    """
    Convert:

        {
            "visuals": [
                {
                    "step_number": 1,
                    "visual_type": "cloud_architecture"
                }
            ]
        }

    into:

        {
            1: {
                "visual_type": "cloud_architecture"
            }
        }
    """

    mapping: dict[int, dict[str, Any]] = {}

    if not isinstance(
        visual_plan,
        dict,
    ):
        return mapping

    visuals = visual_plan.get(
        "visuals",
        [],
    )

    if not isinstance(
        visuals,
        list,
    ):
        return mapping

    for visual in visuals:

        if not isinstance(
            visual,
            dict,
        ):
            continue

        step_number = visual.get(
            "step_number"
        )

        if step_number is None:
            # Backward compatibility
            step_number = visual.get(
                "step"
            )

        try:
            step_number = int(
                step_number
            )
        except (
            TypeError,
            ValueError,
        ):
            continue

        visual_type = _clean(
            visual.get(
                "visual_type",
                "",
            )
        )

        if not visual_type:
            continue

        mapping[step_number] = {
            "visual_type": visual_type,
            "title": _clean(
                visual.get(
                    "title",
                    "",
                )
            ),
            "description": _clean(
                visual.get(
                    "description",
                    "",
                )
            ),
            "purpose": _clean(
                visual.get(
                    "purpose",
                    "",
                )
            ),
        }

    return mapping


# ============================================================
# SOURCE EXTRACTION
# ============================================================

def _extract_step_source(
    step: dict[str, Any],
) -> tuple[str, str]:
    """
    Extract source title and URL from a step.

    Supports:

        "source": {
            "title": "...",
            "url": "..."
        }

    and legacy:

        "source": "https://..."
    """

    source = step.get(
        "source"
    )

    if isinstance(
        source,
        dict,
    ):

        title = _clean(
            source.get(
                "title",
                "",
            )
        )

        url = _safe_url(
            source.get(
                "url",
                "",
            )
        )

        return title, url

    if isinstance(
        source,
        str,
    ):

        url = _safe_url(
            source
        )

        return "", url

    # Legacy direct URL
    url = _safe_url(
        step.get(
            "source_url",
            "",
        )
    )

    title = _clean(
        step.get(
            "source_title",
            "",
        )
    )

    return title, url


# ============================================================
# SOURCE RENDERING
# ============================================================

def _render_step_source(
    step: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render a clickable source under every step.
    """

    title, url = _extract_step_source(
        step
    )

    if not url and not title:
        return

    if not title:
        title = "Verified source"

    safe_title = _escape(
        title
    )

    if url:

        safe_url = html.escape(
            url,
            quote=True,
        )

        story.append(
            Paragraph(
                (
                    f'<link href="{safe_url}">'
                    f"<u>Source: {safe_title}</u>"
                    f"</link>"
                ),
                styles["source"],
            )
        )

        # Display URL as well.
        story.append(
            Paragraph(
                (
                    f'<link href="{safe_url}">'
                    f"{_escape(url)}"
                    f"</link>"
                ),
                styles["source_url"],
            )
        )

    else:

        story.append(
            Paragraph(
                f"Source: {safe_title}",
                styles["source"],
            )
        )


# ============================================================
# BULLET RENDERING
# ============================================================

def _bullet_list(
    items: Any,
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render bullet points safely.
    """

    for item in _clean_list(
        items
    ):

        story.append(
            Paragraph(
                f"• {_escape(item)}",
                styles["bullet"],
            )
        )


# ============================================================
# EXAMPLES
# ============================================================

def _render_examples(
    examples: Any,
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render practical examples.
    """

    items = _clean_list(
        examples
    )

    if not items:
        return

    story.append(
        Paragraph(
            "Examples",
            styles["subheading"],
        )
    )

    for index, example in enumerate(
        items,
        start=1,
    ):

        story.append(
            Paragraph(
                (
                    f"<b>Example {index}:</b> "
                    f"{_escape(example)}"
                ),
                styles["body"],
            )
        )


# ============================================================
# TEXT BOX
# ============================================================

def _render_text_list_box(
    title: str,
    items: Any,
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render tips/common mistakes.
    """

    cleaned_items = _clean_list(
        items
    )

    if not cleaned_items:
        return

    story.append(
        Paragraph(
            _escape(title),
            styles["subheading"],
        )
    )

    _bullet_list(
        cleaned_items,
        styles,
        story,
    )


# ============================================================
# CODE
# ============================================================

def _render_code(
    code: Any,
    language: Any,
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render code using Preformatted so indentation is preserved.
    """

    code_text = _clean(
        code
    )

    if not code_text:
        return

    language_text = _clean(
        language
    ) or "Code"

    story.append(
        Paragraph(
            f"Code ({_escape(language_text)})",
            styles["subheading"],
        )
    )

    story.append(
        Preformatted(
            code_text,
            styles["code"],
            maxLineLength=90,
        )
    )

    story.append(
        Spacer(1, 5)
    )


# ============================================================
# STEP RENDERER
# ============================================================

def _render_step(
    step: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
    visual_mapping: dict[int, dict[str, Any]] | None = None,
):
    """
    Render one complete tutorial step.

    Order:

        Step title
        Explanation
        Key points
        Visual Explanation
        Examples
        Formula
        Code
        Tips
        Common Mistakes
        Source
    """

    visual_mapping = (
        visual_mapping or {}
    )

    number = step.get(
        "number",
        "",
    )

    try:
        step_number = int(
            number
        )
    except (
        TypeError,
        ValueError,
    ):
        step_number = None

    title = _clean(
        step.get(
            "title",
            "",
        )
    )

    if title:

        if step_number is not None:
            heading = (
                f"Step {step_number}: {title}"
            )
        else:
            heading = (
                f"Step: {title}"
            )

    else:

        if step_number is not None:
            heading = (
                f"Step {step_number}"
            )
        else:
            heading = "Step"

    # --------------------------------------------------------
    # STEP HEADING
    # --------------------------------------------------------

    story.append(
        Paragraph(
            _escape(heading),
            styles["step_heading"],
        )
    )

    # --------------------------------------------------------
    # EXPLANATION
    # --------------------------------------------------------

    explanation = _clean(
        step.get(
            "explanation",
            "",
        )
    )

    if explanation:

        story.append(
            _paragraph(
                explanation,
                styles["body"],
            )
        )

    # --------------------------------------------------------
    # KEY POINTS
    # --------------------------------------------------------

    key_points = step.get(
        "key_points",
        [],
    )

    if _clean_list(
        key_points
    ):

        story.append(
            Paragraph(
                "Key Points",
                styles["subheading"],
            )
        )

        _bullet_list(
            key_points,
            styles,
            story,
        )

    # --------------------------------------------------------
    # VISUAL
    # --------------------------------------------------------

    visual_info = None

    if step_number is not None:

        visual_info = visual_mapping.get(
            step_number
        )

    if visual_info:

        visual_type = _clean(
            visual_info.get(
                "visual_type",
                "",
            )
        )

        visual_title = _clean(
            visual_info.get(
                "title",
                "",
            )
        )

        if not visual_title:
            visual_title = title

        if visual_type:

            story.append(
                Spacer(1, 8)
            )

            story.append(
                Paragraph(
                    "Visual Explanation",
                    styles["visual_heading"],
                )
            )

            draw_width = CONTENT_WIDTH
            draw_height = 145

            drawing = Drawing(
                draw_width,
                draw_height,
            )

            draw_visual(
                drawing,
                visual_type,
                draw_width,
                draw_height,
                visual_title,
            )

            story.append(
                drawing
            )

            story.append(
                Spacer(1, 8)
            )

    # --------------------------------------------------------
    # EXAMPLES
    # --------------------------------------------------------

    _render_examples(
        step.get(
            "examples",
            [],
        ),
        styles,
        story,
    )

    # --------------------------------------------------------
    # FORMULA
    # --------------------------------------------------------

    formula = _clean(
        step.get(
            "formula",
            "",
        )
    )

    if formula:

        story.append(
            Paragraph(
                "Formula",
                styles["subheading"],
            )
        )

        story.append(
            Paragraph(
                _escape(formula).replace(
                    "\n",
                    "<br/>",
                ),
                styles["formula"],
            )
        )

        story.append(
            Spacer(1, 5)
        )

    # --------------------------------------------------------
    # CODE
    # --------------------------------------------------------

    _render_code(
        step.get(
            "code",
            "",
        ),
        step.get(
            "code_language",
            "Code",
        ),
        styles,
        story,
    )

    # --------------------------------------------------------
    # TIPS
    # --------------------------------------------------------

    _render_text_list_box(
        "Tips",
        step.get(
            "tips",
            [],
        ),
        styles,
        story,
    )

    # --------------------------------------------------------
    # COMMON MISTAKES
    # --------------------------------------------------------

    _render_text_list_box(
        "Common Mistakes",
        step.get(
            "common_mistakes",
            [],
        ),
        styles,
        story,
    )

    # --------------------------------------------------------
    # SOURCE
    # --------------------------------------------------------

    _render_step_source(
        step,
        styles,
        story,
    )


# ============================================================
# INTRODUCTION
# ============================================================

def _render_intro(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render title, subtitle, introduction,
    learning objectives and prerequisites.
    """

    title = _clean(
        tutorial.get(
            "title",
            "ProcessPDF Tutorial",
        )
    )

    subtitle = _clean(
        tutorial.get(
            "subtitle",
            "",
        )
    )

    introduction = _clean(
        tutorial.get(
            "introduction",
            tutorial.get(
                "overview",
                "",
            ),
        )
    )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    story.append(
        Spacer(1, 12)
    )

    story.append(
        Paragraph(
            _escape(title),
            styles["title"],
        )
    )

    if subtitle:

        story.append(
            Paragraph(
                _escape(subtitle),
                styles["subtitle"],
            )
        )

    story.append(
        Spacer(1, 5)
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=PRIMARY,
            spaceBefore=4,
            spaceAfter=12,
        )
    )

    # --------------------------------------------------------
    # INTRODUCTION
    # --------------------------------------------------------

    if introduction:

        story.append(
            Paragraph(
                "Introduction",
                styles["section_heading"],
            )
        )

        story.append(
            _paragraph(
                introduction,
                styles["body"],
            )
        )

    # --------------------------------------------------------
    # LEARNING OBJECTIVES
    # --------------------------------------------------------

    objectives = tutorial.get(
        "learning_objectives",
        [],
    )

    if _clean_list(
        objectives
    ):

        story.append(
            Paragraph(
                "Learning Objectives",
                styles["section_heading"],
            )
        )

        _bullet_list(
            objectives,
            styles,
            story,
        )

    # --------------------------------------------------------
    # PREREQUISITES
    # --------------------------------------------------------

    prerequisites = tutorial.get(
        "prerequisites",
        [],
    )

    if _clean_list(
        prerequisites
    ):

        story.append(
            Paragraph(
                "Prerequisites",
                styles["section_heading"],
            )
        )

        _bullet_list(
            prerequisites,
            styles,
            story,
        )


# ============================================================
# USE CASES
# ============================================================

def _render_use_cases(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render real-world applications.
    """

    items = tutorial.get(
        "use_cases",
        tutorial.get(
            "applications",
            [],
        ),
    )

    items = _clean_list(
        items
    )

    if not items:
        return

    story.append(
        Paragraph(
            "Real-World Use Cases",
            styles["section_heading"],
        )
    )

    _bullet_list(
        items,
        styles,
        story,
    )


# ============================================================
# ADVANTAGES
# ============================================================

def _render_advantages(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render advantages.
    """

    items = _clean_list(
        tutorial.get(
            "advantages",
            [],
        )
    )

    if not items:
        return

    story.append(
        Paragraph(
            "Advantages",
            styles["section_heading"],
        )
    )

    _bullet_list(
        items,
        styles,
        story,
    )


# ============================================================
# LIMITATIONS
# ============================================================

def _render_limitations(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render limitations.
    """

    items = _clean_list(
        tutorial.get(
            "limitations",
            [],
        )
    )

    if not items:
        return

    story.append(
        Paragraph(
            "Limitations",
            styles["section_heading"],
        )
    )

    _bullet_list(
        items,
        styles,
        story,
    )


# ============================================================
# COMPARISON
# ============================================================

def _render_comparison(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render comparison information.

    Supports:

        [
            "A is ...",
            "B is ..."
        ]

    or dictionaries.
    """

    comparison = tutorial.get(
        "comparison",
        [],
    )

    if not comparison:
        return

    story.append(
        Paragraph(
            "Comparison",
            styles["section_heading"],
        )
    )

    if isinstance(
        comparison,
        dict,
    ):

        for key, value in comparison.items():

            story.append(
                Paragraph(
                    f"<b>{_escape(key)}</b>",
                    styles["subheading"],
                )
            )

            if isinstance(
                value,
                list,
            ):
                _bullet_list(
                    value,
                    styles,
                    story,
                )

            else:
                story.append(
                    _paragraph(
                        value,
                        styles["body"],
                    )
                )

        return

    for item in _as_list(
        comparison
    ):

        if isinstance(
            item,
            dict,
        ):

            left = _clean(
                item.get(
                    "left",
                    item.get(
                        "option_a",
                        "",
                    ),
                )
            )

            right = _clean(
                item.get(
                    "right",
                    item.get(
                        "option_b",
                        "",
                    ),
                )
            )

            if left or right:

                story.append(
                    Paragraph(
                        (
                            f"<b>{_escape(left)}</b> "
                            f"vs "
                            f"<b>{_escape(right)}</b>"
                        ),
                        styles["body"],
                    )
                )

        else:

            text = _clean(
                item
            )

            if text:

                story.append(
                    Paragraph(
                        f"• {_escape(text)}",
                        styles["bullet"],
                    )
                )


# ============================================================
# PRACTICE QUESTIONS
# ============================================================

def _remove_duplicate_number(
    text: str,
) -> str:
    """
    Fix accidental numbering such as:

        1. 1. What is cloud computing?

    into:

        What is cloud computing?
    """

    text = _clean(
        text
    )

    # Repeated numeric prefixes
    text = re.sub(
        r"^\s*(\d+)\.\s*\1\.\s*",
        "",
        text,
    )

    # Remove one leading number because the renderer
    # adds its own numbering.
    text = re.sub(
        r"^\s*\d+\.\s*",
        "",
        text,
    )

    return text.strip()


def _render_practice_questions(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render practice questions.
    """

    questions = tutorial.get(
        "practice_questions",
        [],
    )

    if not questions:
        return

    story.append(
        Paragraph(
            "Practice Questions",
            styles["section_heading"],
        )
    )

    output_index = 1

    for item in _as_list(
        questions
    ):

        question = ""
        answer = ""

        if isinstance(
            item,
            dict,
        ):

            question = _clean(
                item.get(
                    "question",
                    item.get(
                        "text",
                        "",
                    ),
                )
            )

            answer = _clean(
                item.get(
                    "answer",
                    "",
                )
            )

        else:

            question = _clean(
                item
            )

        if not question:
            continue

        question = _remove_duplicate_number(
            question
        )

        story.append(
            Paragraph(
                (
                    f"{output_index}. "
                    f"{_escape(question)}"
                ),
                styles["question"],
            )
        )

        if answer:

            story.append(
                Paragraph(
                    (
                        f"<b>Answer:</b> "
                        f"{_escape(answer)}"
                    ),
                    styles["answer"],
                )
            )

        output_index += 1


# ============================================================
# SUMMARY
# ============================================================

def _render_summary(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render final summary.
    """

    summary = _clean(
        tutorial.get(
            "summary",
            "",
        )
    )

    if not summary:
        return

    story.append(
        Paragraph(
            "Summary",
            styles["section_heading"],
        )
    )

    story.append(
        _paragraph(
            summary,
            styles["body"],
        )
    )


# ============================================================
# FINAL SOURCES
# ============================================================

def _collect_sources(
    tutorial: dict[str, Any],
) -> list[dict[str, str]]:
    """
    Collect unique sources from:

    1. Tutorial-level sources
    2. Step-level sources

    Only HTTP/HTTPS URLs are retained.
    """

    sources = []
    seen_urls = set()

    def add_source(
        title: Any,
        url: Any,
    ):

        safe = _safe_url(
            url
        )

        if not safe:
            return

        if safe in seen_urls:
            return

        seen_urls.add(
            safe
        )

        clean_title = _clean(
            title
        )

        if not clean_title:
            clean_title = safe

        sources.append(
            {
                "title": clean_title,
                "url": safe,
            }
        )

    # --------------------------------------------------------
    # Tutorial sources
    # --------------------------------------------------------

    tutorial_sources = tutorial.get(
        "sources",
        [],
    )

    for source in _as_list(
        tutorial_sources
    ):

        if isinstance(
            source,
            dict,
        ):

            add_source(
                source.get(
                    "title",
                    "",
                ),
                source.get(
                    "url",
                    "",
                ),
            )

        elif isinstance(
            source,
            str,
        ):

            add_source(
                "",
                source,
            )

    # --------------------------------------------------------
    # Step sources
    # --------------------------------------------------------

    steps = tutorial.get(
        "steps",
        [],
    )

    if isinstance(
        steps,
        list,
    ):

        for step in steps:

            if not isinstance(
                step,
                dict,
            ):
                continue

            title, url = _extract_step_source(
                step
            )

            add_source(
                title,
                url,
            )

    return sources


def _render_final_sources(
    tutorial: dict[str, Any],
    styles: dict[str, ParagraphStyle],
    story: list,
):
    """
    Render final Sources & References.
    """

    sources = _collect_sources(
        tutorial
    )

    story.append(
        PageBreak()
    )

    story.append(
        Paragraph(
            "Sources & References",
            styles["section_heading"],
        )
    )

    if not sources:

        story.append(
            _paragraph(
                "No source references were provided.",
                styles["body"],
            )
        )

        return

    story.append(
        _paragraph(
            (
                "The following references were used to "
                "support the tutorial content."
            ),
            styles["body"],
        )
    )

    for index, source in enumerate(
        sources,
        start=1,
    ):

        title = _escape(
            source["title"]
        )

        url = _safe_url(
            source["url"]
        )

        if not url:
            continue

        safe_url = html.escape(
            url,
            quote=True,
        )

        story.append(
            Paragraph(
                (
                    f"{index}. "
                    f'<link href="{safe_url}">'
                    f"<u>{title}</u>"
                    f"</link>"
                ),
                styles["reference"],
            )
        )

        story.append(
            Paragraph(
                (
                    f'<link href="{safe_url}">'
                    f"{_escape(url)}"
                    f"</link>"
                ),
                styles["reference_url"],
            )
        )

        story.append(
            Spacer(
                1,
                7,
            )
        )


# ============================================================
# STYLES
# ============================================================

def _styles() -> dict[str, ParagraphStyle]:
    """
    Create all ReportLab styles.
    """

    base = getSampleStyleSheet()

    return {

        "title": ParagraphStyle(
            "ProcessPDFTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=27,
            alignment=TA_CENTER,
            textColor=DARK,
            spaceAfter=8,
        ),

        "subtitle": ParagraphStyle(
            "ProcessPDFSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=15,
            alignment=TA_CENTER,
            textColor=MUTED,
            spaceAfter=12,
        ),

        "section_heading": ParagraphStyle(
            "ProcessPDFSection",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            textColor=DARK,
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=True,
        ),

        "step_heading": ParagraphStyle(
            "ProcessPDFStep",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=PRIMARY,
            spaceBefore=9,
            spaceAfter=6,
            keepWithNext=True,
        ),

        "subheading": ParagraphStyle(
            "ProcessPDFSubheading",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=14,
            textColor=PRIMARY,
            spaceBefore=6,
            spaceAfter=4,
            keepWithNext=True,
        ),

        "visual_heading": ParagraphStyle(
            "ProcessPDFVisualHeading",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=SECONDARY,
            spaceBefore=5,
            spaceAfter=3,
            keepWithNext=True,
        ),

        "body": ParagraphStyle(
            "ProcessPDFBody",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=TEXT,
            spaceAfter=6,
        ),

        "bullet": ParagraphStyle(
            "ProcessPDFBullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13,
            leftIndent=13,
            firstLineIndent=-8,
            textColor=TEXT,
            spaceAfter=3,
        ),

        "formula": ParagraphStyle(
            "ProcessPDFFFormula",
            parent=base["Code"],
            fontName="Courier",
            fontSize=9,
            leading=13,
            leftIndent=10,
            rightIndent=10,
            textColor=ACCENT,
            backColor=LIGHT_AMBER,
            borderColor=colors.HexColor(
                "#F59E0B"
            ),
            borderWidth=0.5,
            borderPadding=6,
            spaceBefore=3,
            spaceAfter=7,
        ),

        "code": ParagraphStyle(
            "ProcessPDFCode",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.8,
            leading=10.5,
            textColor=TEXT,
            backColor=LIGHT,
            borderColor=colors.HexColor(
                "#D1D5DB"
            ),
            borderWidth=0.5,
            borderPadding=7,
            spaceBefore=3,
            spaceAfter=7,
        ),

        "source": ParagraphStyle(
            "ProcessPDFSource",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=PRIMARY,
            spaceBefore=5,
            spaceAfter=2,
        ),

        "source_url": ParagraphStyle(
            "ProcessPDFSourceURL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7,
            leading=9,
            textColor=MUTED,
            spaceAfter=5,
        ),

        "reference": ParagraphStyle(
            "ProcessPDFReference",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=PRIMARY,
            spaceAfter=1,
        ),

        "reference_url": ParagraphStyle(
            "ProcessPDFReferenceURL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=10,
            textColor=MUTED,
            spaceAfter=4,
        ),

        "question": ParagraphStyle(
            "ProcessPDFQuestion",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=14,
            textColor=DARK,
            spaceBefore=4,
            spaceAfter=3,
        ),

        "answer": ParagraphStyle(
            "ProcessPDFAnswer",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            leftIndent=10,
            textColor=TEXT,
            spaceAfter=6,
        ),
    }


# ============================================================
# PAGE HEADER / FOOTER
# ============================================================

def _header_footer(
    canvas,
    doc,
):
    """
    Add ProcessPDF branding and page number.
    """

    canvas.saveState()

    canvas.setFont(
        "Helvetica",
        8,
    )

    canvas.setFillColor(
        MUTED
    )

    canvas.drawString(
        MARGIN_LEFT,
        10 * mm,
        "ProcessPDF AI",
    )

    canvas.drawRightString(
        PAGE_WIDTH - MARGIN_RIGHT,
        10 * mm,
        f"Page {doc.page}",
    )

    canvas.restoreState()


# ============================================================
# SAFE FILE NAME
# ============================================================

def _safe_filename(
    topic: str,
) -> str:
    """
    Convert topic into a safe PDF filename.
    """

    topic = _clean(
        topic
    )

    if not topic:
        topic = "Tutorial"

    # Replace unsupported filename characters.
    topic = re.sub(
        r"[^A-Za-z0-9._-]+",
        "_",
        topic,
    )

    topic = re.sub(
        r"_+",
        "_",
        topic,
    )

    topic = topic.strip(
        "._-"
    )

    if not topic:
        topic = "Tutorial"

    return (
        f"ProcessPDF_{topic}.pdf"
    )


# ============================================================
# MAIN PDF BUILDER
# ============================================================

def build_process_pdf(
    tutorial: dict[str, Any],
    topic: str,
    output_dir: str = "processpdf_assets",
    generated_visuals: list[dict[str, Any]] | None = None,
    image_paths: dict[int, str] | None = None,
    visual_plan: dict[str, Any] | None = None,
) -> str:
    """
    Build the final ProcessPDF document.

    Parameters
    ----------
    tutorial:
        Tutorial JSON generated by the tutorial writer.

    topic:
        Main topic supplied by the user.

    output_dir:
        Folder where the PDF will be created.

    generated_visuals:
        Reserved for future image-generation support.

    image_paths:
        Backward-compatible visual mapping.

    visual_plan:
        Dynamic visual plan generated by the visual planner.

    Returns
    -------
    str
        Absolute/relative path to generated PDF.
    """

    if not isinstance(
        tutorial,
        dict,
    ):
        raise ValueError(
            "tutorial must be a dictionary."
        )

    os.makedirs(
        output_dir,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # File
    # --------------------------------------------------------

    filename = _safe_filename(
        topic
    )

    output_filepath = os.path.join(
        output_dir,
        filename,
    )

    logger.info(
        "Preparing PDF: %s",
        output_filepath,
    )

    # --------------------------------------------------------
    # Document
    # --------------------------------------------------------

    title = _clean(
        tutorial.get(
            "title",
            topic or "ProcessPDF Tutorial",
        )
    )

    doc = SimpleDocTemplate(
        output_filepath,
        pagesize=A4,
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOTTOM,
        title=title,
        author="ProcessPDF AI",
        subject=(
            f"Educational tutorial about {topic}"
        ),
        allowSplitting=1,
    )

    styles = _styles()

    story: list[Any] = []

    # --------------------------------------------------------
    # Visual mapping from dynamic visual planner
    # --------------------------------------------------------

    visual_mapping = (
        _visual_mapping_from_plan(
            visual_plan
        )
    )

    # --------------------------------------------------------
    # Backward compatibility
    #
    # If visual_plan is unavailable but image_paths contains
    # visual type strings:
    #
    # {
    #     1: "cloud_architecture",
    #     2: "service_models"
    # }
    # --------------------------------------------------------

    if not visual_mapping and image_paths:

        if isinstance(
            image_paths,
            dict,
        ):

            for step_number, visual_type in image_paths.items():

                try:
                    step_number = int(
                        step_number
                    )
                except (
                    TypeError,
                    ValueError,
                ):
                    continue

                if isinstance(
                    visual_type,
                    str,
                ):

                    visual_mapping[
                        step_number
                    ] = {
                        "visual_type": visual_type,
                        "title": "",
                    }

    logger.info(
        "PDF visual mappings: %d",
        len(visual_mapping),
    )

    # --------------------------------------------------------
    # Generated visuals
    #
    # Currently vector diagrams are used directly by
    # draw_visual(). generated_visuals is retained so future
    # PNG/image generation can be added without changing the
    # builder interface.
    # --------------------------------------------------------

    if generated_visuals:
        logger.info(
            "Received %d generated visual records.",
            len(generated_visuals),
        )

    # --------------------------------------------------------
    # Introduction
    # --------------------------------------------------------

    _render_intro(
        tutorial,
        styles,
        story,
    )

    story.append(
        Spacer(1, 8)
    )

    # --------------------------------------------------------
    # Step-by-step tutorial
    # --------------------------------------------------------

    steps = tutorial.get(
        "steps",
        [],
    )

    if isinstance(
        steps,
        list,
    ) and steps:

        story.append(
            Paragraph(
                "Step-by-Step Tutorial",
                styles["section_heading"],
            )
        )

        for index, step in enumerate(
            steps
        ):

            if not isinstance(
                step,
                dict,
            ):
                continue

            _render_step(
                step=step,
                styles=styles,
                story=story,
                visual_mapping=visual_mapping,
            )

            if index < len(steps) - 1:

                story.append(
                    Spacer(
                        1,
                        10,
                    )
                )

                story.append(
                    HRFlowable(
                        width="100%",
                        thickness=0.5,
                        color=colors.HexColor(
                            "#E5E7EB"
                        ),
                        spaceBefore=3,
                        spaceAfter=3,
                    )
                )

    else:

        story.append(
            Paragraph(
                "No tutorial steps were generated.",
                styles["body"],
            )
        )

    # --------------------------------------------------------
    # Comparison
    # --------------------------------------------------------

    _render_comparison(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Use cases
    # --------------------------------------------------------

    _render_use_cases(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Advantages
    # --------------------------------------------------------

    _render_advantages(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Limitations
    # --------------------------------------------------------

    _render_limitations(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Practice
    # --------------------------------------------------------

    _render_practice_questions(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    _render_summary(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Sources
    # --------------------------------------------------------

    _render_final_sources(
        tutorial,
        styles,
        story,
    )

    # --------------------------------------------------------
    # Build
    # --------------------------------------------------------

    doc.build(
        story,
        onFirstPage=_header_footer,
        onLaterPages=_header_footer,
    )

    logger.info(
        "PDF generated successfully: %s",
        output_filepath,
    )

    return output_filepath


# ============================================================
# LANGGRAPH COMPATIBILITY NODE
# ============================================================

def pdf_builder_node(
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    LangGraph-compatible PDF builder node.

    Expected state:

        tutorial_json
        topic
        assets_dir
        visual_plan
        generated_visuals
        image_paths

    Backward compatibility:
        tutorial
    """

    tutorial = state.get(
        "tutorial_json"
    )

    if tutorial is None:

        tutorial = state.get(
            "tutorial"
        )

    if not isinstance(
        tutorial,
        dict,
    ):
        raise RuntimeError(
            "PDF builder could not find tutorial_json in state."
        )

    topic = _clean(
        state.get(
            "topic",
            "Tutorial",
        )
    )

    output_dir = _clean(
        state.get(
            "assets_dir",
            "processpdf_assets",
        )
    )

    visual_plan = state.get(
        "visual_plan",
        {},
    )

    generated_visuals = state.get(
        "generated_visuals",
        [],
    )

    image_paths = state.get(
        "image_paths",
        {},
    )

    logger.info(
        "======================================================"
    )
    logger.info(
        "PROCESSPDF PDF BUILDER"
    )
    logger.info(
        "======================================================"
    )

    pdf_path = build_process_pdf(
        tutorial=tutorial,
        topic=topic,
        output_dir=output_dir,
        generated_visuals=generated_visuals,
        image_paths=image_paths,
        visual_plan=visual_plan,
    )

    logger.info(
        "PDF generated successfully: %s",
        pdf_path,
    )

    return {
        "pdf_path": pdf_path,
        "final_pdf_path": pdf_path,
    }