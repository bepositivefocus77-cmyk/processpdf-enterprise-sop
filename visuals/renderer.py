from pathlib import Path
from typing import Any

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4


WIDTH, HEIGHT = A4


def _draw_box(
    c: canvas.Canvas,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
):
    c.roundRect(
        x,
        y,
        width,
        height,
        8,
        stroke=1,
        fill=0,
    )

    c.setFont("Helvetica-Bold", 11)

    text_width = c.stringWidth(text, "Helvetica-Bold", 11)

    c.drawString(
        x + (width - text_width) / 2,
        y + height / 2 - 4,
        text,
    )


def _draw_arrow(
    c: canvas.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
):
    c.line(x1, y1, x2, y2)

    # Simple arrow head
    size = 5

    if y2 > y1:
        c.line(x2, y2, x2 - size, y2 - size)
        c.line(x2, y2, x2 + size, y2 - size)

    elif x2 > x1:
        c.line(x2, y2, x2 - size, y2 + size)
        c.line(x2, y2, x2 - size, y2 - size)


def _new_canvas(path: Path):
    c = canvas.Canvas(
        str(path),
        pagesize=A4,
    )

    c.setTitle("ProcessPDF Educational Diagram")

    return c


def render_rl_loop(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Reinforcement Learning Interaction",
    )

    box_w = 170
    box_h = 45

    env_x = WIDTH / 2 - box_w / 2
    env_y = HEIGHT - 180

    agent_x = WIDTH / 2 - box_w / 2
    agent_y = HEIGHT - 390

    _draw_box(
        c,
        env_x,
        env_y,
        box_w,
        box_h,
        "Environment",
    )

    _draw_box(
        c,
        agent_x,
        agent_y,
        box_w,
        box_h,
        "Agent",
    )

    _draw_arrow(
        c,
        WIDTH / 2,
        env_y,
        WIDTH / 2,
        agent_y + box_h,
    )

    c.setFont("Helvetica", 10)
    c.drawCentredString(
        WIDTH / 2 + 30,
        (env_y + agent_y + box_h) / 2,
        "State",
    )

    _draw_arrow(
        c,
        WIDTH / 2 + 80,
        agent_y,
        WIDTH / 2 + 80,
        env_y + box_h,
    )

    c.drawString(
        WIDTH / 2 + 90,
        (env_y + agent_y) / 2,
        "Action / Reward",
    )

    c.save()


def render_mdp(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Markov Decision Process",
    )

    labels = [
        "State",
        "Action",
        "Reward",
        "Next State",
    ]

    start_x = 50
    y = HEIGHT / 2
    box_w = 105
    box_h = 50
    gap = 25

    positions = []

    for i, label in enumerate(labels):
        x = start_x + i * (box_w + gap)

        _draw_box(
            c,
            x,
            y,
            box_w,
            box_h,
            label,
        )

        positions.append(x)

    for i in range(len(positions) - 1):
        _draw_arrow(
            c,
            positions[i] + box_w,
            y + box_h / 2,
            positions[i + 1],
            y + box_h / 2,
        )

    c.setFont("Helvetica", 10)
    c.drawCentredString(
        WIDTH / 2,
        y - 60,
        "The agent observes a state, chooses an action, receives a reward, and reaches a new state.",
    )

    c.save()


def render_model_comparison(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Model-Free vs Model-Based RL",
    )

    left_x = 60
    right_x = WIDTH - 230
    y = HEIGHT / 2

    _draw_box(
        c,
        left_x,
        y,
        170,
        70,
        "Model-Free",
    )

    _draw_box(
        c,
        right_x,
        y,
        170,
        70,
        "Model-Based",
    )

    c.setFont("Helvetica", 10)

    c.drawString(left_x + 10, y - 30, "Learns directly from experience")
    c.drawString(left_x + 10, y - 45, "No explicit environment model")

    c.drawString(right_x + 10, y - 30, "Uses a model of the environment")
    c.drawString(right_x + 10, y - 45, "Can plan before acting")

    c.save()


def render_q_learning(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Q-Learning Process",
    )

    labels = [
        "Current State",
        "Choose Action",
        "Receive Reward",
        "Next State",
        "Update Q(s,a)",
    ]

    box_w = 150
    box_h = 42

    x = WIDTH / 2 - box_w / 2
    first_y = HEIGHT - 160
    gap = 65

    for i, label in enumerate(labels):
        y = first_y - i * gap

        _draw_box(
            c,
            x,
            y,
            box_w,
            box_h,
            label,
        )

        if i < len(labels) - 1:
            _draw_arrow(
                c,
                WIDTH / 2,
                y,
                WIDTH / 2,
                y - gap + box_h,
            )

    c.save()


def render_policy_gradient(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Policy Gradient",
    )

    labels = [
        "State",
        "Policy πθ(a|s)",
        "Action",
        "Reward / Return",
        "Update θ",
    ]

    box_w = 160
    box_h = 42

    x = WIDTH / 2 - box_w / 2
    first_y = HEIGHT - 160
    gap = 65

    for i, label in enumerate(labels):
        y = first_y - i * gap

        _draw_box(
            c,
            x,
            y,
            box_w,
            box_h,
            label,
        )

        if i < len(labels) - 1:
            _draw_arrow(
                c,
                WIDTH / 2,
                y,
                WIDTH / 2,
                y - gap + box_h,
            )

    c.save()


def render_actor_critic(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Actor-Critic Architecture",
    )

    _draw_box(
        c,
        70,
        HEIGHT / 2,
        160,
        55,
        "Actor\nPolicy",
    )

    _draw_box(
        c,
        WIDTH - 230,
        HEIGHT / 2,
        160,
        55,
        "Critic\nValue Function",
    )

    _draw_box(
        c,
        WIDTH / 2 - 80,
        HEIGHT - 230,
        160,
        55,
        "Environment",
    )

    _draw_arrow(
        c,
        WIDTH / 2 - 80,
        HEIGHT - 230,
        150,
        HEIGHT / 2 + 55,
    )

    _draw_arrow(
        c,
        WIDTH / 2 + 80,
        HEIGHT - 230,
        WIDTH - 150,
        HEIGHT / 2 + 55,
    )

    c.setFont("Helvetica", 10)

    c.drawCentredString(
        WIDTH / 2,
        HEIGHT / 2 - 35,
        "Actor chooses actions • Critic evaluates actions",
    )

    c.save()


def render_project_flow(path: Path):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 70,
        "Mini RL Project Workflow",
    )

    labels = [
        "Create Environment",
        "Create Agent",
        "Train",
        "Measure Reward",
        "Compare Results",
    ]

    box_w = 150
    box_h = 42

    x = WIDTH / 2 - box_w / 2
    first_y = HEIGHT - 160
    gap = 65

    for i, label in enumerate(labels):
        y = first_y - i * gap

        _draw_box(
            c,
            x,
            y,
            box_w,
            box_h,
            label,
        )

        if i < len(labels) - 1:
            _draw_arrow(
                c,
                WIDTH / 2,
                y,
                WIDTH / 2,
                y - gap + box_h,
            )

    c.save()


def render_concept(path: Path, title: str):
    c = _new_canvas(path)

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(
        WIDTH / 2,
        HEIGHT - 80,
        title[:70],
    )

    _draw_box(
        c,
        WIDTH / 2 - 100,
        HEIGHT / 2,
        200,
        70,
        "Key Concept",
    )

    c.save()


RENDERERS = {
    "rl_loop": render_rl_loop,
    "mdp": render_mdp,
    "model_comparison": render_model_comparison,
    "q_learning": render_q_learning,
    "policy_gradient": render_policy_gradient,
    "actor_critic": render_actor_critic,
    "project_flow": render_project_flow,
}


def generate_visuals(
    visual_plan: dict[str, Any],
    output_dir: str,
) -> dict[int, str]:

    output_path = Path(output_dir)
    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    image_paths: dict[int, str] = {}

    for visual in visual_plan.get("visuals", []):

        step_number = visual.get("step_number")
        visual_type = visual.get("visual_type")
        title = visual.get("title", "Concept")

        if not step_number:
            continue

        filename = (
            f"step_{step_number}_{visual_type}.pdf"
        )

        path = output_path / filename

        renderer = RENDERERS.get(visual_type)

        if renderer:
            renderer(path)
        else:
            render_concept(path, title)

        image_paths[int(step_number)] = str(path)

    return image_paths