"""
ProcessPDF Canvas-native educational visuals.

This file is deliberately independent of the Drawing-based helpers in
processpdf_agent.pdf.helpers. Every visual is drawn directly on a
reportlab.pdfgen.canvas.Canvas.
"""

from __future__ import annotations

from typing import Any, Callable
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

VISUAL_WIDTH = 170
VISUAL_HEIGHT = 125

WHITE = colors.white
TEXT = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")
PRIMARY = colors.HexColor("#2563EB")
PRIMARY_LIGHT = colors.HexColor("#DBEAFE")
GREEN = colors.HexColor("#16A34A")
GREEN_LIGHT = colors.HexColor("#DCFCE7")
ORANGE = colors.HexColor("#EA580C")
ORANGE_LIGHT = colors.HexColor("#FFEDD5")
RED = colors.HexColor("#DC2626")
RED_LIGHT = colors.HexColor("#FEE2E2")
PURPLE = colors.HexColor("#7C3AED")
PURPLE_LIGHT = colors.HexColor("#EDE9FE")
GRAY_LIGHT = colors.HexColor("#F3F4F6")
GRAY_BORDER = colors.HexColor("#D1D5DB")


# ---------- Canvas primitives ----------

def _text_width(text: Any, font_name: str = "Helvetica",
                font_size: float = 9) -> float:
    return stringWidth(str(text), font_name, font_size)


def _canvas_text(canvas: Canvas, text: Any, x: float, y: float,
                 font: str = "Helvetica", size: float = 8,
                 color=TEXT) -> None:
    canvas.setFont(font, size)
    canvas.setFillColor(color)
    canvas.drawString(x, y, str(text))


def _center_text(canvas: Canvas, text: Any, x: float, y: float,
                 width: float, font: str = "Helvetica",
                 size: float = 8, color=TEXT) -> None:
    text = str(text)
    canvas.setFont(font, size)
    canvas.setFillColor(color)
    tw = _text_width(text, font, size)
    canvas.drawString(x + max(0, (width - tw) / 2), y, text)


def _wrap(text: Any, width: float, size: float = 7,
          font: str = "Helvetica") -> list[str]:
    words = str(text).split()
    if not words:
        return [""]
    out, line = [], words[0]
    for word in words[1:]:
        candidate = line + " " + word
        if _text_width(candidate, font, size) <= width:
            line = candidate
        else:
            out.append(line)
            line = word
    out.append(line)
    return out


def _box(canvas: Canvas, x: float, y: float, w: float, h: float,
         text: Any = "", fill=WHITE, stroke=GRAY_BORDER,
         size: float = 7) -> None:
    canvas.setFillColor(fill)
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(0.8)
    canvas.roundRect(x, y, w, h, 6, fill=1, stroke=1)
    if text:
        lines = _wrap(text, w - 8, size)[:3]
        lh = size + 2
        ty = y + h / 2 + (len(lines) - 1) * lh / 2 - size * .35
        for line in lines:
            _center_text(canvas, line, x, ty, w, size=size)
            ty -= lh


def _circle(canvas: Canvas, x: float, y: float, r: float,
            text: str = "", fill=WHITE, stroke=GRAY_BORDER,
            size: float = 6.5) -> None:
    canvas.setFillColor(fill)
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(.8)
    canvas.circle(x, y, r, fill=1, stroke=1)
    if text:
        lines = _wrap(text, r * 1.5, size)[:2]
        lh = size + 1
        ty = y + (len(lines) - 1) * lh / 2 - size * .35
        for line in lines:
            _center_text(canvas, line, x-r, ty, 2*r, size=size)
            ty -= lh


def _arrow_right(canvas: Canvas, x1: float, y: float, x2: float,
                 stroke=PRIMARY) -> None:
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(1)
    canvas.line(x1, y, x2, y)
    a = 3.5
    canvas.line(x2, y, x2-a, y+a)
    canvas.line(x2, y, x2-a, y-a)


def _arrow_left(canvas: Canvas, x1: float, y: float, x2: float,
                stroke=PRIMARY) -> None:
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(1)
    canvas.line(x1, y, x2, y)
    a = 3.5
    canvas.line(x2, y, x2+a, y+a)
    canvas.line(x2, y, x2+a, y-a)


def _arrow_down(canvas: Canvas, x: float, y1: float, y2: float,
                stroke=PRIMARY) -> None:
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(1)
    canvas.line(x, y1, x, y2)
    a = 3.5
    canvas.line(x, y2, x-a, y2+a)
    canvas.line(x, y2, x+a, y2+a)


def _title(canvas: Canvas, x: float, y: float, w: float, title: str) -> None:
    title = str(title or "Concept")
    size = 8
    while size > 5.5 and _text_width(title, "Helvetica", size) > w:
        size -= .5
    _center_text(canvas, title, x, y, w, font="Helvetica-Bold", size=size)


# ---------- Generic visuals ----------

def _draw_concept(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Key Concept"))
    _circle(canvas, x+w/2, y+h/2+5, min(w,h)*.20,
            visual.get("label", "Concept"),
            fill=PRIMARY_LIGHT, stroke=PRIMARY)
    _box(canvas, x+7, y+7, w-14, 22,
         visual.get("description", "Understand the idea and apply it."),
         fill=GRAY_LIGHT, stroke=GRAY_BORDER, size=6)


def _draw_flowchart(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Process Flow"))
    labels = visual.get("labels") or ["Input", "Process", "Output"]
    labels = [str(v) for v in labels[:4]]
    gap = 5
    bw = (w-8-gap*(len(labels)-1))/len(labels)
    bx = x+4
    fills = [PRIMARY_LIGHT, ORANGE_LIGHT, GREEN_LIGHT, PURPLE_LIGHT]
    strokes = [PRIMARY, ORANGE, GREEN, PURPLE]
    for i, label in enumerate(labels):
        _box(canvas, bx, y+43, bw, 32, label,
             fill=fills[i%4], stroke=strokes[i%4], size=6.2)
        if i < len(labels)-1:
            _arrow_right(canvas, bx+bw+1, y+59, bx+bw+gap-1)
        bx += bw+gap


def _draw_algorithm(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Algorithm"))
    labels = visual.get("steps") or ["Initialize", "Compute", "Update", "Repeat"]
    for i, label in enumerate([str(v) for v in labels[:4]]):
        by = y+h-31-i*23
        _box(canvas, x+15, by, w-30, 19, f"{i+1}. {label}",
             fill=PRIMARY_LIGHT if i%2 == 0 else GRAY_LIGHT,
             stroke=PRIMARY, size=5.8)
        if i < 3:
            _arrow_down(canvas, x+w/2, by-1, by-5)


def _draw_formula(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Formula"))
    _box(canvas, x+7, y+37, w-14, 40,
         visual.get("formula", "y = f(x)"),
         fill=PRIMARY_LIGHT, stroke=PRIMARY, size=8)
    if visual.get("description"):
        _center_text(canvas, visual["description"], x+8, y+18,
                     w-16, size=5.8)


def _draw_code(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Code"))
    canvas.setFillColor(colors.HexColor("#111827"))
    canvas.setStrokeColor(colors.HexColor("#374151"))
    canvas.roundRect(x+5, y+7, w-10, h-25, 5, fill=1, stroke=1)
    lines = str(visual.get("code", "model.fit(X_train, y_train)")).splitlines()[:7]
    ty = y+h-32
    for line in lines:
        _canvas_text(canvas, line[:40], x+10, ty,
                     font="Courier", size=5.2, color=WHITE)
        ty -= 8


def _draw_comparison(canvas, x, y, w, h, visual=None):
    visual = visual or {}
    _title(canvas, x, y+h-9, w, visual.get("title", "Comparison"))
    bw = w/2-9
    _box(canvas, x+5, y+37, bw, 48, visual.get("left", "Option A"),
         fill=PRIMARY_LIGHT, stroke=PRIMARY, size=6.5)
    _box(canvas, x+w/2+4, y+37, bw, 48, visual.get("right", "Option B"),
         fill=GREEN_LIGHT, stroke=GREEN, size=6.5)
    _center_text(canvas, "vs.", x+w/2-12, y+21, 24,
                 font="Helvetica-Bold", size=6, color=MUTED)


# ---------- Machine Learning visuals ----------

def _draw_ml_concept(canvas, x, y, w, h):
    _title(canvas, x, y+h-9, w, "What Is Machine Learning?")
    bw = (w-24)/3
    labels = [("Data", PRIMARY_LIGHT, PRIMARY),
              ("Learn\npatterns", ORANGE_LIGHT, ORANGE),
              ("Prediction", GREEN_LIGHT, GREEN)]
    for i, (label, fill, stroke) in enumerate(labels):
        bx = x+4+i*(bw+6)
        _box(canvas, bx, y+40, bw, 34, label,
             fill=fill, stroke=stroke, size=6.2)
        if i < 2:
            _arrow_right(canvas, bx+bw+1, y+57, bx+bw+5)
    _box(canvas, x+10, y+9, w-20, 21,
         "Learn patterns from examples → make useful predictions.",
         fill=GRAY_LIGHT, stroke=GRAY_BORDER, size=5.8)


def _draw_ml_types(canvas, x, y, w, h):
    _title(canvas, x, y+h-9, w, "Types of Machine Learning")
    items = [("Supervised", PRIMARY_LIGHT, PRIMARY),
             ("Unsupervised", PURPLE_LIGHT, PURPLE),
             ("Semi-supervised", ORANGE_LIGHT, ORANGE),
             ("Reinforcement", GREEN_LIGHT, GREEN)]
    bw = (w-18)/2
    pos = [(x+4,y+55),(x+10+bw,y+55),(x+4,y+19),(x+10+bw,y+19)]
    for (label, fill, stroke), (bx,by) in zip(items,pos):
        _box(canvas,bx,by,bw,30,label,fill=fill,stroke=stroke,size=6)


def _draw_data_preprocessing(canvas, x, y, w, h):
    _title(canvas, x, y+h-9, w, "Data Preprocessing")
    labels = [("Raw data",GRAY_LIGHT,GRAY_BORDER),
              ("Clean",PRIMARY_LIGHT,PRIMARY),
              ("Transform",ORANGE_LIGHT,ORANGE),
              ("Features",GREEN_LIGHT,GREEN)]
    bw=(w-25)/4
    for i,(label,fill,stroke) in enumerate(labels):
        bx=x+3+i*(bw+6)
        _box(canvas,bx,y+43,bw,31,label,fill=fill,stroke=stroke,size=5.6)
        if i<3:
            _arrow_right(canvas,bx+bw+1,y+58,bx+bw+5)
    _box(canvas,x+18,y+10,w-36,19,
         "Missing values • encoding • scaling • train/test split",
         fill=GRAY_LIGHT,stroke=GRAY_BORDER,size=5.3)


def _draw_linear_regression(canvas, x, y, w, h):
    _title(canvas,x,y+h-9,w,"Linear Regression")
    px,py=x+18,y+24
    pw,ph=w-30,h-43
    canvas.setStrokeColor(GRAY_BORDER); canvas.setLineWidth(.6)
    canvas.rect(px,py,pw,ph,fill=0,stroke=1)
    canvas.setStrokeColor(TEXT)
    canvas.line(px,py,px+pw,py); canvas.line(px,py,px,py+ph)
    pts=[(.12,.20),(.27,.34),(.42,.43),(.57,.57),(.73,.68),(.88,.82)]
    canvas.setFillColor(PRIMARY)
    for rx,ry in pts:
        canvas.circle(px+rx*pw,py+ry*ph,2.1,fill=1,stroke=0)
    canvas.setStrokeColor(ORANGE); canvas.setLineWidth(1.4)
    canvas.line(px+.08*pw,py+.16*ph,px+.92*pw,py+.86*ph)
    _canvas_text(canvas,"x",px+pw-3,py-9,size=5,color=MUTED)
    _canvas_text(canvas,"y",px-9,py+ph-2,size=5,color=MUTED)


def _draw_model_evaluation(canvas, x, y, w, h):
    _title(canvas,x,y+h-9,w,"Model Evaluation")
    metrics=[("Accuracy","Correct predictions"),
             ("Precision","Relevant positives"),
             ("Recall","Found positives"),
             ("F1","Balanced score")]
    bw=(w-18)/2
    for i,(name,desc) in enumerate(metrics):
        bx=x+4+(i%2)*(bw+6); by=y+48-(i//2)*37
        fill=PRIMARY_LIGHT if i%2==0 else GREEN_LIGHT
        stroke=PRIMARY if i%2==0 else GREEN
        _box(canvas,bx,by,bw,29,"",fill=fill,stroke=stroke)
        _center_text(canvas,name,bx,by+17,bw,
                     font="Helvetica-Bold",size=6.2)
        _center_text(canvas,desc,bx,by+7,bw,size=5)


def _draw_neural_network(canvas, x, y, w, h):
    _title(canvas,x,y+h-9,w,"Neural Network")
    layers=[(x+22,[y+31,y+57,y+83]),
            (x+w/2,[y+20,y+41,y+62,y+83]),
            (x+w-22,[y+38,y+65])]
    for (xa,ya),(xb,yb) in zip(layers,layers[1:]):
        for a in ya:
            for b in yb:
                canvas.setStrokeColor(GRAY_BORDER); canvas.setLineWidth(.35)
                canvas.line(xa,a,xb,b)
    for i,(cx,ys) in enumerate(layers):
        fill=[PRIMARY_LIGHT,PURPLE_LIGHT,GREEN_LIGHT][i]
        stroke=[PRIMARY,PURPLE,GREEN][i]
        for cy in ys:
            _circle(canvas,cx,cy,5,fill=fill,stroke=stroke)
    for cx,label in [(x+22,"Input"),(x+w/2,"Hidden"),(x+w-22,"Output")]:
        _center_text(canvas,label,cx-23,y+8,46,
                     font="Helvetica-Bold",size=5.5,color=MUTED)


def _draw_deep_learning_architecture(canvas, x, y, w, h):
    _title(canvas,x,y+h-9,w,"Deep Learning Architecture")
    labels=[("Input",PRIMARY_LIGHT,PRIMARY),
            ("Layers",PURPLE_LIGHT,PURPLE),
            ("Activation",ORANGE_LIGHT,ORANGE),
            ("Output",GREEN_LIGHT,GREEN)]
    bw=(w-27)/4
    for i,(label,fill,stroke) in enumerate(labels):
        bx=x+3+i*(bw+6)
        _box(canvas,bx,y+43,bw,34,label,fill=fill,stroke=stroke,size=5.6)
        if i<3:
            _arrow_right(canvas,bx+bw+1,y+60,bx+bw+5)
    _box(canvas,x+15,y+10,w-30,19,
         "More layers → richer learned representations",
         fill=GRAY_LIGHT,stroke=GRAY_BORDER,size=5.7)


# ---------- Reinforcement learning visuals ----------

def _draw_rl_loop(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Reinforcement Learning Loop")
    cy=y+h/2-5
    _box(canvas,x+7,cy+20,48,27,"Agent",fill=PRIMARY_LIGHT,stroke=PRIMARY,size=6.2)
    _box(canvas,x+w-55,cy+20,48,27,"Environment",
         fill=GREEN_LIGHT,stroke=GREEN,size=5.7)
    _box(canvas,x+w/2-25,y+15,50,22,"Reward",
         fill=ORANGE_LIGHT,stroke=ORANGE,size=6)
    _arrow_right(canvas,x+57,cy+34,x+w-58)
    _arrow_left(canvas,x+w-57,cy+27,x+58)
    _arrow_down(canvas,x+w/2,cy+19,y+39)


def _draw_mdp(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Markov Decision Process")
    items=[("State",PRIMARY_LIGHT,PRIMARY),("Action",ORANGE_LIGHT,ORANGE),
           ("Reward",GREEN_LIGHT,GREEN),("Next state",PURPLE_LIGHT,PURPLE)]
    bx=x+3
    for label,fill,stroke in items:
        _box(canvas,bx,y+47,39,28,label,fill=fill,stroke=stroke,size=5.4)
        if bx < x+120: _arrow_right(canvas,bx+40,y+61,bx+44)
        bx+=42


def _draw_q_learning(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Q-Learning Update")
    _box(canvas,x+6,y+47,w-12,35,
         "Q(s,a) ← Q(s,a) + α[r + γ max Q(s′,a′) − Q(s,a)]",
         fill=PRIMARY_LIGHT,stroke=PRIMARY,size=5.7)
    _box(canvas,x+15,y+14,w-30,20,
         "Estimate value → observe reward → update",
         fill=GRAY_LIGHT,stroke=GRAY_BORDER,size=5.7)


def _draw_policy_gradient(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Policy Gradient")
    _box(canvas,x+8,y+50,w-16,29,"Policy π(a|s)",
         fill=PRIMARY_LIGHT,stroke=PRIMARY,size=7)
    _arrow_down(canvas,x+w/2,y+48,y+39)
    _box(canvas,x+18,y+13,w-36,26,
         "Increase parameters that improve expected return",
         fill=GREEN_LIGHT,stroke=GREEN,size=5.6)


def _draw_actor_critic(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Actor-Critic")
    _box(canvas,x+8,y+50,w-16,25,"State",
         fill=GRAY_LIGHT,stroke=GRAY_BORDER,size=6.5)
    _arrow_down(canvas,x+w/2,y+48,y+39)
    _box(canvas,x+7,y+12,w/2-11,27,"Actor\npolicy",
         fill=PRIMARY_LIGHT,stroke=PRIMARY,size=5.8)
    _box(canvas,x+w/2+4,y+12,w/2-11,27,"Critic\nvalue",
         fill=ORANGE_LIGHT,stroke=ORANGE,size=5.8)


# ---------- Cloud / architecture visuals ----------

def _draw_project_flow(canvas,x,y,w,h,visual=None):
    visual=visual or {}
    _draw_flowchart(canvas,x,y,w,h,
                    {"title":visual.get("title","Project Flow"),
                     "labels":visual.get("labels") or
                     ["Input","Plan","Process","Output"]})


def _draw_cloud_architecture(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Cloud Architecture")
    _box(canvas,x+7,y+61,w-14,27,"Client / User",
         fill=PRIMARY_LIGHT,stroke=PRIMARY,size=6.3)
    _arrow_down(canvas,x+w/2,y+59,y+51)
    _box(canvas,x+20,y+29,w-40,22,"API / Application",
         fill=PURPLE_LIGHT,stroke=PURPLE,size=6)
    _arrow_down(canvas,x+w/2,y+27,y+20)
    _box(canvas,x+34,y+3,w-68,17,"Cloud Services",
         fill=GREEN_LIGHT,stroke=GREEN,size=5.5)


def _draw_service_models(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Cloud Service Models")
    labels=[("IaaS",PRIMARY_LIGHT,PRIMARY),("PaaS",ORANGE_LIGHT,ORANGE),
            ("SaaS",GREEN_LIGHT,GREEN)]
    bw=(w-18)/3
    for i,(label,fill,stroke) in enumerate(labels):
        _box(canvas,x+4+i*(bw+5),y+42,bw,38,label,
             fill=fill,stroke=stroke,size=6.5)


def _draw_deployment_models(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Deployment Models")
    labels=[("Public",PRIMARY_LIGHT,PRIMARY),
            ("Private",PURPLE_LIGHT,PURPLE),
            ("Hybrid",GREEN_LIGHT,GREEN)]
    bw=(w-18)/3
    for i,(label,fill,stroke) in enumerate(labels):
        _box(canvas,x+4+i*(bw+5),y+43,bw,32,label,
             fill=fill,stroke=stroke,size=6)


def _draw_virtualization(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Virtualization")
    _box(canvas,x+15,y+58,w-30,23,"Physical Hardware",
         fill=GRAY_LIGHT,stroke=GRAY_BORDER,size=6)
    _arrow_down(canvas,x+w/2,y+55,y+47)
    for i,label in enumerate(["VM 1","VM 2","VM 3"]):
        _box(canvas,x+7+i*53,y+15,46,30,label,
             fill=PRIMARY_LIGHT,stroke=PRIMARY,size=6)


def _draw_security(canvas,x,y,w,h,visual=None):
    _title(canvas,x,y+h-9,w,"Security Layers")
    for i,label in enumerate(["Identity","Network","Data","Monitoring"]):
        _box(canvas,x+12,y+14+i*20,w-24,15,label,
             fill=RED_LIGHT if i==0 else GRAY_LIGHT,
             stroke=RED if i==0 else GRAY_BORDER,size=5.5)


_RENDERERS: dict[str, Callable[..., None]] = {
    "concept": _draw_concept,
    "flowchart": _draw_flowchart,
    "algorithm": _draw_algorithm,
    "formula": _draw_formula,
    "code": _draw_code,
    "comparison": _draw_comparison,

    "ml_concept": _draw_ml_concept,
    "ml_types": _draw_ml_types,
    "data_preprocessing": _draw_data_preprocessing,
    "linear_regression": _draw_linear_regression,
    "model_evaluation": _draw_model_evaluation,
    "neural_network": _draw_neural_network,
    "deep_learning_architecture": _draw_deep_learning_architecture,

    "rl_loop": _draw_rl_loop,
    "mdp": _draw_mdp,
    "q_learning": _draw_q_learning,
    "policy_gradient": _draw_policy_gradient,
    "actor_critic": _draw_actor_critic,

    "project_flow": _draw_project_flow,
    "cloud_architecture": _draw_cloud_architecture,
    "service_models": _draw_service_models,
    "deployment_models": _draw_deployment_models,
    "virtualization": _draw_virtualization,
    "security": _draw_security,
}


def draw_visual(
    canvas: Canvas,
    visual_type: str,
    x: float,
    y: float,
    width: float = VISUAL_WIDTH,
    height: float = VISUAL_HEIGHT,
    visual: dict[str, Any] | None = None,
) -> None:
    """Draw an educational visual on a ReportLab Canvas."""
    visual = visual or {}
    key = str(visual_type or "concept").strip().lower()
    renderer = _RENDERERS.get(key, _draw_concept)

    # ML renderers use their own fixed content layout.
    ml_renderers = {
        _draw_ml_concept, _draw_ml_types, _draw_data_preprocessing,
        _draw_linear_regression, _draw_model_evaluation,
        _draw_neural_network, _draw_deep_learning_architecture,
    }

    try:
        if renderer in ml_renderers:
            renderer(canvas, x, y, width, height)
        else:
            renderer(canvas, x, y, width, height, visual)
    except Exception:
        # Canvas-native fallback; never call Drawing.add().
        _draw_concept(
            canvas, x, y, width, height,
            {"title": visual.get("title", key.replace("_", " ").title()),
             "label": key.replace("_", " ").title()},
        )


__all__ = ["VISUAL_WIDTH", "VISUAL_HEIGHT", "draw_visual"]
