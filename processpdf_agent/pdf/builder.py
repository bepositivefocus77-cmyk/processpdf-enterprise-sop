
from __future__ import annotations

import os
from datetime import date
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    KeepTogether,
)

from .helpers import _clean_text, _safe_filename
from .styles import (
    CONTENT_HEIGHT,
    CONTENT_WIDTH,
    MARGIN_BOTTOM,
    MARGIN_LEFT,
    MARGIN_RIGHT,
    MARGIN_TOP,
    PAGE_HEIGHT,
    PAGE_WIDTH,
    PRIMARY,
    TEXT_MUTED,
    STYLES,
)

from .sections import (
    _render_intro,
    _render_use_cases,
    _render_advantages,
    _render_limitations,
    _render_comparison,
    _render_summary,
)

from .steps import _render_step

from .practice import (
    _render_practice_questions,
)

from .sources import (
    _collect_sources,
    _render_final_sources,
)


# ============================================================
# PDF DOCUMENT
# ============================================================

class ProcessPDFDocTemplate(BaseDocTemplate):
    """Base ReportLab document used by ProcessPDF."""

    def __init__(
        self,
        filename: str,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            filename,
            pagesize=A4,
            rightMargin=MARGIN_RIGHT,
            leftMargin=MARGIN_LEFT,
            topMargin=MARGIN_TOP,
            bottomMargin=MARGIN_BOTTOM,
            **kwargs,
        )

        frame = Frame(
            MARGIN_LEFT,
            MARGIN_BOTTOM,
            CONTENT_WIDTH,
            CONTENT_HEIGHT,
            id="normal",
        )

        template = PageTemplate(
            id="ProcessPDF",
            frames=[frame],
            onPage=_header_footer,
        )

        self.addPageTemplates(
            [template]
        )


# ============================================================
# HEADER / FOOTER
# ============================================================

def _header_footer(
    canvas,
    doc,
) -> None:
    """
    Draw a simple professional header/footer on every page.
    """

    canvas.saveState()

    page_number = canvas.getPageNumber()

    # --------------------------------------------------------
    # Header line
    # --------------------------------------------------------

    header_y = PAGE_HEIGHT - 11 * mm

    brand_hex = getattr(doc, "brand_color", "") or ""
    try:
        accent_color = colors.HexColor(brand_hex) if brand_hex else PRIMARY
    except Exception:
        accent_color = PRIMARY
    canvas.setStrokeColor(accent_color)
    canvas.setLineWidth(
        0.6
    )

    canvas.line(
        MARGIN_LEFT,
        header_y,
        PAGE_WIDTH - MARGIN_RIGHT,
        header_y,
    )

    canvas.setFont(
        "Helvetica-Bold",
        7.5,
    )

    canvas.setFillColor(
        TEXT_MUTED
    )

    company_label = getattr(doc, "company_name", "") or "ProcessPDF"
    canvas.drawString(MARGIN_LEFT, header_y + 3, company_label)

    canvas.setFont(
        "Helvetica",
        7,
    )

    canvas.drawRightString(
        PAGE_WIDTH - MARGIN_RIGHT,
        header_y + 3,
        ("Standard Operating Procedure (SOP)" if getattr(doc, "doc_mode", "tutorial") == "sop" else ("Standard Operating Procedure (SOP)" if getattr(doc, "doc_mode", "tutorial") == "sop" else ("Standard Operating Procedure (SOP)" if getattr(doc, "doc_mode", "tutorial") == "sop" else "AI-Generated Learning Tutorial"))),
    )

    # --------------------------------------------------------
    # Footer line
    # --------------------------------------------------------

    footer_y = 10 * mm

    canvas.setStrokeColor(
        colors.HexColor("#E5E7EB")
    )

    canvas.setLineWidth(
        0.5
    )

    canvas.line(
        MARGIN_LEFT,
        footer_y + 7,
        PAGE_WIDTH - MARGIN_RIGHT,
        footer_y + 7,
    )

    canvas.setFont(
        "Helvetica",
        7,
    )

    canvas.setFillColor(
        TEXT_MUTED
    )

    footer_org = f"{company_label} • Powered by ProcessPDF" if getattr(doc, "company_name", "") else "Generated by ProcessPDF"
    canvas.drawString(MARGIN_LEFT, footer_y, footer_org)

    canvas.drawCentredString(
        PAGE_WIDTH / 2,
        footer_y,
        f"Page {page_number}",
    )

    canvas.drawRightString(
        PAGE_WIDTH - MARGIN_RIGHT,
        footer_y,
        ("Internal Operations â€¢ Draft (Pending Human Review)" if getattr(doc, "doc_mode", "tutorial") == "sop" else ("Internal Operations â€¢ Draft (Pending Human Review)" if getattr(doc, "doc_mode", "tutorial") == "sop" else ("Internal Operations â€¢ Draft (Pending Human Review)" if getattr(doc, "doc_mode", "tutorial") == "sop" else "Educational use"))),
    )

    canvas.restoreState()


# ============================================================
# TUTORIAL DATA HELPERS
# ============================================================

def _get_steps(
    tutorial: dict[str, Any],
) -> list[dict[str, Any]]:
    """Extract tutorial steps from the tutorial JSON."""

    steps = (
        tutorial.get("steps")
        or tutorial.get("tutorial_steps")
        or tutorial.get("process")
        or []
    )

    if isinstance(
        steps,
        dict,
    ):
        steps = list(
            steps.values()
        )

    if not isinstance(
        steps,
        (list, tuple),
    ):
        return []

    normalized = []

    for step in steps:
        if isinstance(
            step,
            dict,
        ):
            normalized.append(step)

    return normalized


def _get_title(
    tutorial: dict[str, Any],
    topic: str,
) -> str:
    """Determine the final PDF title."""

    title = (
        tutorial.get("title")
        or tutorial.get("topic")
        or topic
        or "ProcessPDF Tutorial"
    )

    title = _clean_text(
        title
    )

    return title or "ProcessPDF Tutorial"


def _safe_output_directory(
    output_dir: str,
) -> Path:
    """Create and return the output directory."""

    directory = Path(
        output_dir
        or "processpdf_assets"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    return directory


def _build_filename(
    tutorial: dict[str, Any],
    topic: str,
) -> str:
    """Create a safe PDF filename."""

    title = _get_title(
        tutorial,
        topic,
    )

    safe_name = _safe_filename(
        title
    )

    if not safe_name:
        safe_name = "ProcessPDF_Tutorial"

    if not safe_name.lower().endswith(
        ".pdf"
    ):
        safe_name += ".pdf"

    return safe_name


# ============================================================
# OPTIONAL DOCUMENT TITLE PAGE
# ============================================================

def _render_cover(
    tutorial: dict[str, Any],
    topic: str,
) -> list:
    """
    Render the opening title area.

    The detailed introduction is rendered separately by
    sections.py. This cover keeps the first page visually
    clean without duplicating the entire introduction.
    """

    title = _get_title(
        tutorial,
        topic,
    )

    subtitle = _clean_text(
        tutorial.get(
            "subtitle",
            "",
        )
    )

    story = []

    story.append(
        Spacer(1, 18)
    )

    story.append(
        Paragraph(
            title,
            STYLES["title"],
        )
    )

    if subtitle:
        story.append(
            Spacer(1, 4)
        )

        story.append(
            Paragraph(
                subtitle,
                STYLES["subtitle"],
            )
        )

    story.append(
        Spacer(1, 12)
    )

    return story


# ============================================================
# STEP RENDERING
# ============================================================

def _render_steps(
    steps: list[dict[str, Any]],
    image_paths: dict[int, str] | None = None,
    visual_plan: dict[str, Any] | None = None,
) -> list:
    """
    Render all tutorial steps.

    Visual information can come from either image_paths or the
    visual plan. The step renderer itself decides how to display
    the visual.
    """

    story = []

    image_paths = image_paths or {}
    visual_plan = visual_plan or {}

    planned_visuals = (
        visual_plan.get("visuals", [])
        if isinstance(
            visual_plan,
            dict,
        )
        else []
    )

    visual_by_step: dict[int, dict[str, Any]] = {}

    for visual in planned_visuals:
        if not isinstance(
            visual,
            dict,
        ):
            continue

        step_number = visual.get(
            "step_number"
        )

        if step_number is None:
            continue

        try:
            step_number = int(
                step_number
            )
        except (
            TypeError,
            ValueError,
        ):
            continue

        visual_by_step[
            step_number
        ] = visual

    for index, step in enumerate(
        steps,
        start=1,
    ):
        step = dict(step)

        # ----------------------------------------------------
        # Preserve explicit step number if valid.
        # Otherwise use list position.
        # ----------------------------------------------------

        raw_number = step.get("step_number")

        if raw_number is None:
          raw_number = step.get("number")
 
        try:
            step_number = int(
                raw_number
            )
        except (
            TypeError,
            ValueError,
        ):
            step_number = index

        step["step_number"] = (
            step_number
        )

        # ----------------------------------------------------
        # Attach planned visual when the step doesn't already
        # contain one.
        # ----------------------------------------------------

        if (
            "visual" not in step
            and step_number in visual_by_step
        ):
            visual = visual_by_step[
                step_number
            ]

            if isinstance(
                visual,
                dict,
            ):
                visual_type = visual.get(
                    "visual_type"
                )

                if visual_type:
                    step["visual"] = {
                        "visual_type": visual_type,
                        **visual,
                    }

        # ----------------------------------------------------
        # Attach generated image if available.
        # ----------------------------------------------------

        if step_number in image_paths:
            step["image_path"] = (
                image_paths[
                    step_number
                ]
            )

        story.extend(
            _render_step(
                step,
                step_number,
                visual=step.get("visual"),
            )
        )

    return story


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
    Build a complete ProcessPDF tutorial.

    Parameters
    ----------
    tutorial:
        Structured tutorial dictionary produced by the tutorial
        writer/refiner.

    topic:
        Original topic requested by the user.

    output_dir:
        Directory in which the generated PDF is saved.

    generated_visuals:
        Optional generated visual metadata.

    image_paths:
        Optional mapping of step number -> image path.

    visual_plan:
        Optional visual-agent output.

    Returns
    -------
    str
        Absolute path to the generated PDF.
    """

    if not isinstance(
        tutorial,
        dict,
    ):
        raise TypeError(
            "tutorial must be a dictionary"
        )

    # --------------------------------------------------------
    # Normalize optional values
    # --------------------------------------------------------

    generated_visuals = (
        generated_visuals or []
    )

    image_paths = (
        image_paths or {}
    )

    visual_plan = (
        visual_plan or {}
    )

    # --------------------------------------------------------
    # Output path
    # --------------------------------------------------------

    output_directory = (
        _safe_output_directory(
            output_dir
        )
    )

    filename = _build_filename(
        tutorial,
        topic,
    )

    output_path = (
        output_directory
        / filename
    )

    # --------------------------------------------------------
    # Build document
    # --------------------------------------------------------

    document = ProcessPDFDocTemplate(
        str(output_path)
    )

    story = []

    # --------------------------------------------------------
    # Cover/title
    # --------------------------------------------------------

    story.extend(
        _render_cover(
            tutorial,
            topic,
        )
    )

    # --------------------------------------------------------
    # Introduction
    # --------------------------------------------------------

    # The intro renderer also supports the title, but we avoid
    # repeating the title by temporarily removing title fields.
    intro_tutorial = dict(
        tutorial
    )

    intro_tutorial.pop(
        "title",
        None,
    )

    intro_tutorial.pop(
        "topic",
        None,
    )

    story.extend(
        _render_intro(
            intro_tutorial
        )
    )

    # --------------------------------------------------------
    # Comparison
    # --------------------------------------------------------

    story.extend(
        _render_comparison(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Tutorial steps
    # --------------------------------------------------------

    steps = _get_steps(
        tutorial
    )

    if steps:
        story.append(
            Spacer(1, 5)
        )

        story.append(
            Paragraph(
                "Step-by-Step Tutorial",
                STYLES["section"],
            )
        )

        story.extend(
            _render_steps(
                steps,
                image_paths=image_paths,
                visual_plan=visual_plan,
            )
        )

    # --------------------------------------------------------
    # Use cases
    # --------------------------------------------------------

    story.extend(
        _render_use_cases(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Advantages
    # --------------------------------------------------------

    story.extend(
        _render_advantages(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Limitations
    # --------------------------------------------------------

    story.extend(
        _render_limitations(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Practice questions
    # --------------------------------------------------------

    story.extend(
        _render_practice_questions(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    story.extend(
        _render_summary(
            tutorial
        )
    )

    # --------------------------------------------------------
    # Sources & references
    # --------------------------------------------------------

    sources = _collect_sources(
        tutorial
    )

    story.extend(
        _render_final_sources(
            sources
        )
    )

    # --------------------------------------------------------
    # Empty tutorial protection
    # --------------------------------------------------------

    if not story:
        story.append(
            Paragraph(
                "No tutorial content was generated.",
                STYLES["body"],
            )
        )

    # --------------------------------------------------------
    # Generate PDF
    # --------------------------------------------------------

        branding = tutorial.get("_branding") or {}
    document.company_name = _clean_text((tutorial.get("_branding") or {}).get("company_name", ""))
    document.brand_color = _clean_text((tutorial.get("_branding") or {}).get("brand_color", ""))
    document.doc_mode = "sop" if tutorial.get("_sop_mode") else "tutorial"
    document.build(story)

    # --------------------------------------------------------
    # Return absolute path
    # --------------------------------------------------------

    return str(
        output_path.resolve()
    )


# ============================================================
# PUBLIC EXPORTS
# ============================================================

__all__ = [
    "build_process_pdf",
    "ProcessPDFDocTemplate",
]


