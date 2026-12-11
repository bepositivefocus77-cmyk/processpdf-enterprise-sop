
from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm


# ============================================================
# PAGE CONSTANTS
# ============================================================

PAGE_WIDTH, PAGE_HEIGHT = A4

MARGIN_LEFT = 18 * mm
MARGIN_RIGHT = 18 * mm
MARGIN_TOP = 18 * mm
MARGIN_BOTTOM = 18 * mm


# ============================================================
# COLOR PALETTE
# ============================================================

PRIMARY = colors.HexColor("#2563EB")
PRIMARY_DARK = colors.HexColor("#1D4ED8")
PRIMARY_LIGHT = colors.HexColor("#DBEAFE")

TEXT = colors.HexColor("#111827")
TEXT_MUTED = colors.HexColor("#4B5563")

BACKGROUND = colors.HexColor("#F8FAFC")
WHITE = colors.white

BORDER = colors.HexColor("#D1D5DB")
BORDER_LIGHT = colors.HexColor("#E5E7EB")

SUCCESS = colors.HexColor("#15803D")
SUCCESS_LIGHT = colors.HexColor("#DCFCE7")

WARNING = colors.HexColor("#B45309")
WARNING_LIGHT = colors.HexColor("#FEF3C7")

DANGER = colors.HexColor("#B91C1C")
DANGER_LIGHT = colors.HexColor("#FEE2E2")

CODE_BACKGROUND = colors.HexColor("#F3F4F6")
CODE_BORDER = colors.HexColor("#D1D5DB")

SOURCE_COLOR = colors.HexColor("#2563EB")


# ============================================================
# FONT CONSTANTS
# ============================================================

FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_ITALIC = "Helvetica-Oblique"

CODE_FONT = "Courier"
CODE_FONT_BOLD = "Courier-Bold"


# ============================================================
# BASE STYLES
# ============================================================

def create_styles() -> dict[str, ParagraphStyle]:
    """
    Create and return all ReportLab paragraph styles used by
    the ProcessPDF builder.

    Keeping styles in one module makes the PDF renderer easier
    to maintain and prevents formatting definitions from being
    mixed with PDF-building logic.
    """

    sample = getSampleStyleSheet()

    styles: dict[str, ParagraphStyle] = {}

    # --------------------------------------------------------
    # Title
    # --------------------------------------------------------

    styles["title"] = ParagraphStyle(
        "ProcessPDFTitle",
        parent=sample["Title"],
        fontName=FONT_BOLD,
        fontSize=25,
        leading=30,
        textColor=TEXT,
        alignment=TA_CENTER,
        spaceAfter=10,
    )

    # --------------------------------------------------------
    # Subtitle
    # --------------------------------------------------------

    styles["subtitle"] = ParagraphStyle(
        "ProcessPDFSubtitle",
        parent=sample["Normal"],
        fontName=FONT_REGULAR,
        fontSize=11,
        leading=16,
        textColor=TEXT_MUTED,
        alignment=TA_CENTER,
        spaceAfter=14,
    )

    # --------------------------------------------------------
    # Section heading
    # --------------------------------------------------------

    styles["section"] = ParagraphStyle(
        "ProcessPDFSection",
        parent=sample["Heading1"],
        fontName=FONT_BOLD,
        fontSize=17,
        leading=21,
        textColor=PRIMARY_DARK,
        alignment=TA_LEFT,
        spaceBefore=12,
        spaceAfter=8,
    )

    # --------------------------------------------------------
    # Subsection heading
    # --------------------------------------------------------

    styles["subsection"] = ParagraphStyle(
        "ProcessPDFSubsection",
        parent=sample["Heading2"],
        fontName=FONT_BOLD,
        fontSize=13,
        leading=17,
        textColor=TEXT,
        alignment=TA_LEFT,
        spaceBefore=8,
        spaceAfter=5,
    )

    # --------------------------------------------------------
    # Step heading
    # --------------------------------------------------------

    styles["step_heading"] = ParagraphStyle(
        "ProcessPDFStepHeading",
        parent=sample["Heading2"],
        fontName=FONT_BOLD,
        fontSize=14,
        leading=18,
        textColor=PRIMARY_DARK,
        alignment=TA_LEFT,
        spaceBefore=9,
        spaceAfter=6,
    )

    # --------------------------------------------------------
    # Normal body text
    # --------------------------------------------------------

    styles["body"] = ParagraphStyle(
        "ProcessPDFBody",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=10,
        leading=15,
        textColor=TEXT,
        alignment=TA_LEFT,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Small body text
    # --------------------------------------------------------

    styles["small"] = ParagraphStyle(
        "ProcessPDFSmall",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=8.5,
        leading=12,
        textColor=TEXT_MUTED,
        alignment=TA_LEFT,
        spaceAfter=4,
    )

    # --------------------------------------------------------
    # Intro / objective text
    # --------------------------------------------------------

    styles["intro"] = ParagraphStyle(
        "ProcessPDFIntro",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=10.5,
        leading=16,
        textColor=TEXT,
        alignment=TA_LEFT,
        spaceAfter=8,
    )

    # --------------------------------------------------------
    # Bullet text
    # --------------------------------------------------------

    styles["bullet"] = ParagraphStyle(
        "ProcessPDFBullet",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=10,
        leading=14,
        textColor=TEXT,
        leftIndent=15,
        firstLineIndent=-8,
        bulletIndent=4,
        spaceAfter=4,
    )

    # --------------------------------------------------------
    # Small bullet text
    # --------------------------------------------------------

    styles["bullet_small"] = ParagraphStyle(
        "ProcessPDFBulletSmall",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=8.5,
        leading=12,
        textColor=TEXT,
        leftIndent=13,
        firstLineIndent=-7,
        bulletIndent=4,
        spaceAfter=3,
    )

    # --------------------------------------------------------
    # Example heading
    # --------------------------------------------------------

    styles["example_heading"] = ParagraphStyle(
        "ProcessPDFExampleHeading",
        parent=sample["Heading3"],
        fontName=FONT_BOLD,
        fontSize=10.5,
        leading=14,
        textColor=PRIMARY_DARK,
        spaceBefore=5,
        spaceAfter=4,
    )

    # --------------------------------------------------------
    # Formula
    # --------------------------------------------------------

    styles["formula"] = ParagraphStyle(
        "ProcessPDFFFormula",
        parent=sample["BodyText"],
        fontName=FONT_BOLD,
        fontSize=11,
        leading=16,
        textColor=TEXT,
        alignment=TA_CENTER,
        spaceBefore=5,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Code
    # --------------------------------------------------------

    styles["code"] = ParagraphStyle(
        "ProcessPDFCode",
        parent=sample["Code"],
        fontName=CODE_FONT,
        fontSize=7.5,
        leading=10,
        textColor=TEXT,
        backColor=CODE_BACKGROUND,
        borderColor=CODE_BORDER,
        borderWidth=0.5,
        borderPadding=6,
        leftIndent=0,
        rightIndent=0,
        spaceBefore=4,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Tip
    # --------------------------------------------------------

    styles["tip"] = ParagraphStyle(
        "ProcessPDFTip",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=9,
        leading=13,
        textColor=TEXT,
        backColor=SUCCESS_LIGHT,
        borderColor=SUCCESS,
        borderWidth=0.6,
        borderPadding=7,
        spaceBefore=5,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Warning
    # --------------------------------------------------------

    styles["warning"] = ParagraphStyle(
        "ProcessPDFWarning",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=9,
        leading=13,
        textColor=TEXT,
        backColor=WARNING_LIGHT,
        borderColor=WARNING,
        borderWidth=0.6,
        borderPadding=7,
        spaceBefore=5,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Mistake / limitation
    # --------------------------------------------------------

    styles["mistake"] = ParagraphStyle(
        "ProcessPDFMistake",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=9,
        leading=13,
        textColor=TEXT,
        backColor=DANGER_LIGHT,
        borderColor=DANGER,
        borderWidth=0.6,
        borderPadding=7,
        spaceBefore=5,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Source link
    # --------------------------------------------------------

    styles["source"] = ParagraphStyle(
        "ProcessPDFSource",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=7.5,
        leading=10,
        textColor=SOURCE_COLOR,
        alignment=TA_LEFT,
        spaceBefore=3,
        spaceAfter=5,
    )

    # --------------------------------------------------------
    # Final source
    # --------------------------------------------------------

    styles["final_source"] = ParagraphStyle(
        "ProcessPDFFinalSource",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=8,
        leading=11,
        textColor=SOURCE_COLOR,
        alignment=TA_LEFT,
        leftIndent=5,
        spaceAfter=5,
    )

    # --------------------------------------------------------
    # Practice question
    # --------------------------------------------------------

    styles["practice"] = ParagraphStyle(
        "ProcessPDFPractice",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=10,
        leading=15,
        textColor=TEXT,
        leftIndent=5,
        spaceAfter=7,
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    styles["summary"] = ParagraphStyle(
        "ProcessPDFSummary",
        parent=sample["BodyText"],
        fontName=FONT_REGULAR,
        fontSize=10,
        leading=15,
        textColor=TEXT,
        backColor=PRIMARY_LIGHT,
        borderColor=PRIMARY,
        borderWidth=0.6,
        borderPadding=8,
        spaceBefore=5,
        spaceAfter=8,
    )

    # --------------------------------------------------------
    # Footer
    # --------------------------------------------------------

    styles["footer"] = ParagraphStyle(
        "ProcessPDFFooter",
        parent=sample["Normal"],
        fontName=FONT_REGULAR,
        fontSize=7,
        leading=9,
        textColor=TEXT_MUTED,
        alignment=TA_CENTER,
    )

    return styles


# ============================================================
# DEFAULT STYLE COLLECTION
# ============================================================

STYLES = create_styles()


def get_styles() -> dict[str, ParagraphStyle]:
    """
    Return the shared ProcessPDF styles.

    A function is provided instead of requiring every module
    to access the global dictionary directly.
    """

    return STYLES.copy()


# ============================================================
# PAGE DIMENSIONS
# ============================================================

CONTENT_WIDTH = (
    PAGE_WIDTH
    - MARGIN_LEFT
    - MARGIN_RIGHT
)

CONTENT_HEIGHT = (
    PAGE_HEIGHT
    - MARGIN_TOP
    - MARGIN_BOTTOM
)


__all__ = [
    "PAGE_WIDTH",
    "PAGE_HEIGHT",
    "MARGIN_LEFT",
    "MARGIN_RIGHT",
    "MARGIN_TOP",
    "MARGIN_BOTTOM",
    "CONTENT_WIDTH",
    "CONTENT_HEIGHT",
    "PRIMARY",
    "PRIMARY_DARK",
    "PRIMARY_LIGHT",
    "TEXT",
    "TEXT_MUTED",
    "WHITE",
    "BORDER",
    "BORDER_LIGHT",
    "SUCCESS",
    "SUCCESS_LIGHT",
    "WARNING",
    "WARNING_LIGHT",
    "DANGER",
    "DANGER_LIGHT",
    "CODE_BACKGROUND",
    "CODE_BORDER",
    "SOURCE_COLOR",
    "FONT_REGULAR",
    "FONT_BOLD",
    "FONT_ITALIC",
    "CODE_FONT",
    "CODE_FONT_BOLD",
    "create_styles",
    "get_styles",
    "STYLES",
]
