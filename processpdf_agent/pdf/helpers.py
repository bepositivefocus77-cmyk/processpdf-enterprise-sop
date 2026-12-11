from __future__ import annotations









import html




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




from reportlab.pdfbase.pdfmetrics import stringWidth




from reportlab.pdfgen.canvas import Canvas




from reportlab.platypus import Paragraph














# ============================================================




# TEXT CLEANING




# ============================================================









_REPLACEMENTS = {




    # Zero-width / invisible characters




    "\u200b": "",




    "\u200c": "",




    "\u200d": "",




    "\ufeff": "",









    # PDF / text extraction artifacts




    "\u25a0": "-",       # ■




    "\ufffd": "",        # replacement character �









    # Unicode dash / hyphen normalization




    "\u2010": "-",       # hyphen ‐




    "\u2011": "-",       # non-breaking hyphen -




    "\u2012": "-",       # figure dash ‒




    "\u2013": "-",       # en dash –




    "\u2014": "-",       # em dash —




    "\u2015": "-",       # horizontal bar ―




    "\u2212": "-",       # mathematical minus −









    # Quote normalization




    "\u2018": "'",       # ‘




    "\u2019": "'",       # ’




    "\u201a": "'",       # ‚




    "\u201b": "'",       # ‛




    "\u201c": '"',       # “




    "\u201d": '"',       # ”




    "\u201e": '"',       # „




    "\u201f": '"',       # ‟









    # Non-breaking space




    "\u00a0": " ",









    # Common pasted bullet artifact




    "â€¢": "•",




}














def _clean_text(text: Any) -> str:




    """




    Clean normal tutorial prose.









    Features:




    - Removes PDF-breaking artifacts.




    - Normalizes Unicode punctuation.




    - Normalizes Unicode dash/hyphen characters.




    - Normalizes spaces and tabs.




    - Preserves paragraph/newline boundaries.




    - Does not aggressively remove useful Unicode characters.




    """









    if text is None:




        return ""









    text = str(text)









    # --------------------------------------------------------




    # Apply replacements




    # --------------------------------------------------------









    for old, new in _REPLACEMENTS.items():




        text = text.replace(old, new)









    # --------------------------------------------------------




    # Normalize line endings




    # --------------------------------------------------------









    text = text.replace("\r\n", "\n")




    text = text.replace("\r", "\n")









    # --------------------------------------------------------




    # Normalize spaces and tabs in normal prose




    # --------------------------------------------------------









    text = re.sub(r"[ \t]+", " ", text)









    # --------------------------------------------------------




    # Prevent excessive blank lines




    # --------------------------------------------------------









    text = re.sub(r"\n{3,}", "\n\n", text)









    return text.strip()














# ============================================================




# BACKWARD COMPATIBILITY




# ============================================================









# The original monolithic pdf_builder.py used _clean().




# Keep this alias so older code continues to work.









_clean = _clean_text














# ============================================================




# CODE CLEANING




# ============================================================









def _clean_code(value: Any) -> str:




    """




    Clean generated source code while preserving indentation,




    line structure, and the original final newline.









    Important:




    - Leading spaces are preserved.




    - Python indentation is preserved.




    - Markdown code fences are removed.




    - PDF/LLM artifacts are cleaned.




    - Trailing whitespace on individual lines is removed.




    - A final newline is preserved when the input had one.




    """









    if value is None:




        return ""









    text = str(value)









    # --------------------------------------------------------




    # Normalize line endings




    # --------------------------------------------------------









    text = text.replace("\r\n", "\n")




    text = text.replace("\r", "\n")









    # Remember whether the original code ended with a newline.




    had_trailing_newline = text.endswith("\n")









    # --------------------------------------------------------




    # Remove Markdown code fences




    # --------------------------------------------------------









    lines = text.split("\n")









    if lines and lines[0].strip().startswith("```"):




        lines = lines[1:]









    if lines and lines[-1].strip() == "```":




        lines = lines[:-1]









    text = "\n".join(lines)









    # --------------------------------------------------------




    # Fix PDF / LLM artifacts




    # --------------------------------------------------------









    replacements = {




        "\u25a0": "-",       # ■




        "\ufffd": "",        # �









        # Unicode dash/hyphen characters




        "\u2010": "-",




        "\u2011": "-",




        "\u2012": "-",




        "\u2013": "-",




        "\u2014": "-",




        "\u2015": "-",




        "\u2212": "-",









        "\u00a0": " ",




        "\u200b": "",




        "\u200c": "",




        "\u200d": "",




        "\ufeff": "",




    }









    for old, new in replacements.items():




        text = text.replace(old, new)









    # --------------------------------------------------------




    # Remove trailing whitespace from each line




    #




    # IMPORTANT:




    # Do NOT remove leading spaces.




    # Leading spaces are required for Python indentation.




    # --------------------------------------------------------









    text = "\n".join(




        line.rstrip()




        for line in text.split("\n")




    )









    # --------------------------------------------------------




    # Remove excessive blank lines




    # --------------------------------------------------------









    while "\n\n\n" in text:




        text = text.replace("\n\n\n", "\n\n")









    # --------------------------------------------------------




    # Restore final newline if the original had one




    # --------------------------------------------------------









    if had_trailing_newline and not text.endswith("\n"):




        text += "\n"









    return text














# ============================================================




# FORMULA CLEANING




# ============================================================









def _clean_formula(formula: Any) -> str:




    """




    Clean formulas without aggressively modifying whitespace




    or mathematical notation.




    """









    if formula is None:




        return ""









    formula = str(formula)









    for old, new in _REPLACEMENTS.items():




        formula = formula.replace(old, new)









    return formula.strip()














# ============================================================




# HTML / REPORTLAB HELPERS




# ============================================================









def _escape(text: Any) -> str:




    """




    Clean and HTML-escape text for ReportLab.




    """









    cleaned = _clean_text(text).replace(r"\$", "$").replace("`", "")


    cleaned = re.sub(r"\\\((.*?)\\\)", r"\1", cleaned)
    cleaned = re.sub(r"\$([^$]{1,60})\$", r"\1", cleaned)
    for k, v in {
        r"\theta": "θ", r"\eta": "η", r"\nabla": "∇", r"\sum": "Σ",
        r"\hat{y}": "ŷ", r"\log": "log", r"\frac": "", r"\mathcal": "",
    }.items():
        cleaned = cleaned.replace(k, v)
    cleaned = re.sub(r"[_^]\{([^}]+)\}", r"\1", cleaned)


    escaped = html.escape(cleaned)


    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)














def _safe_url(url: Any) -> str:




    """




    Accept only normal HTTP/HTTPS URLs.




    """









    if not url:




        return ""









    url = str(url).strip()









    if re.match(r"^https?://", url, re.IGNORECASE):




        return url









    return ""














def _paragraph(




    text: Any,




    style,




):




    """




    Create a ReportLab Paragraph safely.









    Newlines in the input are converted to ReportLab <br/>




    elements.




    """









    cleaned = _clean_text(text).replace(r"\$", "$").replace("`", "")









    if not cleaned:




        return Paragraph("", style)









    escaped = html.escape(cleaned)









    # Preserve line breaks.




    escaped = escaped.replace("\n", "<br/>")









    return Paragraph(




        escaped,




        style,




    )














# ============================================================




# LIST HELPERS




# ============================================================









def _as_list(value: Any) -> list:




    """




    Convert common tutorial values into a list.









    Examples:




        None        -> []




        "hello"     -> ["hello"]




        ["a", "b"]  -> ["a", "b"]




        ("a", "b")  -> ["a", "b"]




        123         -> [123]




    """









    if value is None:




        return []









    if isinstance(value, list):




        return value









    if isinstance(value, tuple):




        return list(value)









    if isinstance(value, str):




        return [value]









    return [value]














def _clean_list(value: Any) -> list[str]:




    """




    Clean a list of tutorial strings.









    Supports dictionaries containing:




        text




        content




        description




    """









    result: list[str] = []









    for item in _as_list(value):









        if isinstance(item, dict):




            text = (




                item.get("text")




                or item.get("content")




                or item.get("description")




                or ""




            )




        else:




            text = item









        text = _clean_text(text)









        if text:




            result.append(text)









    return result














# ============================================================




# FILE / FILENAME HELPERS




# ============================================================









def _safe_filename(name: str) -> str:




    """




    Convert a topic into a filesystem-safe filename.









    Example:




        "Cloud Computing: Beginner Guide"









        ->









        "Cloud_Computing_Beginner_Guide"




    """









    name = _clean_text(name)









    # Windows-invalid filename characters.




    name = re.sub(




        r'[<>:"/\\|?*]',




        "_",




        name,




    )









    # Replace whitespace with underscores.




    name = re.sub(




        r"\s+",




        "_",




        name,




    )









    # Collapse repeated underscores.




    name = re.sub(




        r"_+",




        "_",




        name,




    )









    # Remove problematic leading/trailing characters.




    name = name.strip("._ ")









    return name or "Tutorial"














# ============================================================




# DRAWING HELPERS




# ============================================================









def _draw_box(




    drawing: Drawing,




    x: float,




    y: float,




    width: float,




    height: float,




    text: str,




    fill=colors.white,




    stroke=colors.HexColor("#2563EB"),




    radius: float = 6,




):




    """




    Draw a rounded rectangle with centered text.




    """









    drawing.add(




        Rect(




            x,




            y,




            width,




            height,




            rx=radius,




            ry=radius,




            fillColor=fill,




            strokeColor=stroke,




            strokeWidth=1.2,




        )




    )









    drawing.add(




        String(




            x + width / 2,




            y + height / 2 - 4,




            _clean_text(text),




            textAnchor="middle",




            fontSize=9,




            fillColor=colors.HexColor("#111827"),




        )




    )














def _draw_label(




    drawing: Drawing,




    x: float,




    y: float,




    text: str,




    font_size: float = 9,




):




    """




    Draw a centered label.




    """









    drawing.add(




        String(




            x,




            y,




            _clean_text(text),




            textAnchor="middle",




            fontSize=font_size,




            fillColor=colors.HexColor("#111827"),




        )




    )














def _draw_arrow_right(




    drawing: Drawing,




    x1: float,




    y: float,




    x2: float,




    color=colors.HexColor("#2563EB"),




):




    """




    Draw a horizontal right-facing arrow.




    """









    drawing.add(




        Line(




            x1,




            y,




            x2,




            y,




            strokeColor=color,




            strokeWidth=1.5,




        )




    )









    arrow_size = 5









    drawing.add(




        Polygon(




            [




                x2,




                y,




                x2 - arrow_size,




                y + arrow_size / 2,




                x2 - arrow_size,




                y - arrow_size / 2,




            ],




            fillColor=color,




            strokeColor=color,




        )




    )














def _draw_arrow_left(




    drawing: Drawing,




    x1: float,




    y: float,




    x2: float,




    color=colors.HexColor("#2563EB"),




):




    """




    Draw a horizontal left-facing arrow.




    """









    drawing.add(




        Line(




            x1,




            y,




            x2,




            y,




            strokeColor=color,




            strokeWidth=1.5,




        )




    )









    arrow_size = 5









    drawing.add(




        Polygon(




            [




                x1,




                y,




                x1 + arrow_size,




                y + arrow_size / 2,




                x1 + arrow_size,




                y - arrow_size / 2,




            ],




            fillColor=color,




            strokeColor=color,




        )




    )














def _draw_arrow_down(




    drawing: Drawing,




    x: float,




    y1: float,




    y2: float,




    color=colors.HexColor("#2563EB"),




):




    """




    Draw a downward-facing arrow.




    """









    drawing.add(




        Line(




            x,




            y1,




            x,




            y2,




            strokeColor=color,




            strokeWidth=1.5,




        )




    )









    arrow_size = 5









    drawing.add(




        Polygon(




            [




                x,




                y2,




                x - arrow_size / 2,




                y2 + arrow_size,




                x + arrow_size / 2,




                y2 + arrow_size,




            ],




            fillColor=color,




            strokeColor=color,




        )




    )














def _draw_arrow_up(




    drawing: Drawing,




    x: float,




    y1: float,




    y2: float,




    color=colors.HexColor("#2563EB"),




):




    """




    Draw an upward-facing arrow.




    """









    drawing.add(




        Line(




            x,




            y1,




            x,




            y2,




            strokeColor=color,




            strokeWidth=1.5,




        )




    )









    arrow_size = 5









    drawing.add(




        Polygon(




            [




                x,




                y2,




                x - arrow_size / 2,




                y2 - arrow_size,




                x + arrow_size / 2,




                y2 - arrow_size,




            ],




            fillColor=color,




            strokeColor=color,




        )




    )














def _draw_circle(




    drawing: Drawing,




    x: float,




    y: float,




    radius: float,




    text: str = "",




    fill=colors.white,




    stroke=colors.HexColor("#2563EB"),




):




    """




    Draw a circle with optional centered text.




    """









    drawing.add(




        Circle(




            x,




            y,




            radius,




            fillColor=fill,




            strokeColor=stroke,




            strokeWidth=1.2,




        )




    )









    if text:




        drawing.add(




            String(




                x,




                y - 3,




                _clean_text(text),




                textAnchor="middle",




                fontSize=8,




                fillColor=colors.HexColor("#111827"),




            )




        )














def _draw_line(




    drawing: Drawing,




    x1: float,




    y1: float,




    x2: float,




    y2: float,




    color=colors.HexColor("#2563EB"),




    width: float = 1.2,




):




    """




    Draw a simple line.




    """









    drawing.add(




        Line(




            x1,




            y1,




            x2,




            y2,




            strokeColor=color,




            strokeWidth=width,




        )




    )














# ============================================================




# TEXT MEASUREMENT




# ============================================================









def _text_width(




    text: Any,




    font_name: str = "Helvetica",




    font_size: float = 9,




) -> float:




    """




    Return the approximate ReportLab width of a string.




    """









    cleaned = _clean_text(text).replace(r"\$", "$").replace("`", "")









    if not cleaned:




        return 0.0









    return stringWidth(




        cleaned,




        font_name,




        font_size,




    )














# ============================================================




# CANVAS TEXT HELPER




# ============================================================









def _canvas_text(




    canvas: Canvas,




    x: float,




    y: float,




    text: Any,




    font_name: str = "Helvetica",




    font_size: float = 9,




):




    """




    Safely draw cleaned text directly onto a ReportLab canvas.




    """









    cleaned = _clean_text(text).replace(r"\$", "$").replace("`", "")









    if not cleaned:




        return









    canvas.setFont(




        font_name,




        font_size,




    )









    canvas.drawString(




        x,




        y,




        cleaned,




    )














# ============================================================




# PUBLIC API




# ============================================================









__all__ = [




    "_REPLACEMENTS",




    "_clean_text",




    "_clean",




    "_clean_code",




    "_clean_formula",




    "_escape",




    "_safe_url",




    "_paragraph",




    "_as_list",




    "_clean_list",




    "_safe_filename",




    "_draw_box",




    "_draw_label",




    "_draw_arrow_right",




    "_draw_arrow_left",




    "_draw_arrow_down",




    "_draw_arrow_up",




    "_draw_circle",




    "_draw_line",




    "_text_width",




    "_canvas_text",




]