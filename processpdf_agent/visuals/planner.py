"""







ProcessPDF Visual Planner















Selects an educational visual type for each tutorial step.







"""















from __future__ import annotations







import re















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







    This prevents every step in a tutorial from receiving







    the same visual.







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















    # ============================================================







    # MACHINE LEARNING







    # ============================================================















    ml_rules = [







        (







            "ml_concept",







            [







                "what is machine learning",







                "machine learning is",







                "introduction to machine learning",







                "machine learning concept",







                "machine learning follows",







                "learn patterns from data",







                "learn from data",







            ],







        ),















        (







            "ml_types",







            [







                "supervised learning",







                "unsupervised learning",







                "semi-supervised learning",







                "reinforcement learning",







                "types of machine learning",







                "major types of machine learning",







                "machine learning paradigms",







                "supervised vs",







                "supervised versus",







            ],







        ),















        (







            "data_preprocessing",







            [







                "data preprocessing",







                "data preparation",







                "feature engineering",







                "feature scaling",







                "missing values",







                "missing data",







                "encoding categorical",







                "train test split",







                "training validation test",







                "data collection",







                "cleaning data",







                "data cleaning",







                "standardscaler",







                "normalization",







            ],







        ),















        (







            "linear_regression",







            [







                "linear regression",







                "gradient descent",







                "regression line",







                "regression model",







                "linear model",







                "least squares",







                "mean squared error",







                "ridge regression",







                "lasso regression",







            ],







        ),















        (







            "model_evaluation",







            [







                "model evaluation",







                "evaluation metrics",







                "accuracy",







                "precision",







                "recall",







                "f1-score",







                "f1 score",







                "rmse",







                "mae",







                "roc auc",







                "cross-validation",







                "cross validation",







                "k-fold",







                "k fold",







                "overfitting",







                "underfitting",







                "generalization",







            ],







        ),















        (







            "neural_network",







            [







                "neural network",







                "neural networks",







                "artificial neural network",







                "ann",







                "perceptron",







                "neuron",







                "hidden layer",







                "input layer",







                "output layer",







                "backpropagation",







                "back propagation",







                "activation function",







                "feed-forward network",







                "feed forward network",







            ],







        ),















        (







            "deep_learning_architecture",







            [







                "deep learning",







                "deep neural network",







                "deep neural networks",







                "cnn",







                "convolutional neural network",







                "convolutional layer",







                "rnn",







                "recurrent neural network",







                "lstm",







                "transformer",







                "advanced neural network",







                "advanced deep learning",







                "deep learning architecture",







                "reinforcement learning",







                "q-learning",







                "deep q network",







                "dqn",







            ],







        ),







    ]















    # ============================================================







    # CLOUD COMPUTING







    # ============================================================















    cloud_rules = [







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







    ]















    # ============================================================







    # GENERIC VISUALS







    # ============================================================















    generic_rules = [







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















    # ============================================================







    # PRIORITY ORDER







    #







    # ML-specific rules first.







    # Then Cloud-specific rules.







    # Then generic rules.







    # ============================================================















    best_type = "concept"







    best_score = 0















    all_rules = ml_rules + cloud_rules + generic_rules















    for visual_type, keywords in all_rules:







        score = _score(step_text, keywords)















        if score > best_score:







            best_score = score







            best_type = visual_type















    # ============================================================







    # TOPIC-LEVEL FALLBACK







    # ============================================================















    if best_score == 0:















        if "cloud computing" in topic_text:







            best_type = "cloud_architecture"















        elif (







            "machine learning" in topic_text







            or "deep learning" in topic_text







        ):







            best_type = "ml_concept"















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







            "topic": "Machine Learning",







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















        raw_points = step.get("key_points") or []

        labels = [" ".join(re.sub(r"[`*$]", "", str(p)).split()[:2])[:18] for p in raw_points[:4] if str(p).strip()]

        if len(labels) < 2:

            labels = ["Prepare", "Execute", "Verify"]

        if visual_type == "concept":

            visual_type = "flowchart"

        visuals.append(

            {

                "step_number": index,

                "visual_type": visual_type,

                "title": _text(step.get("title")) or f"Step {index}",

                "label": (_text(step.get("title")) or f"Step {index}")[:28],

                "labels": labels,

                "steps": labels,

                "description": _text(step.get("explanation"))[:95],

            }

        )















    return {







        "topic": topic,







        "visuals": visuals,







    }























__all__ = [







    "create_visual_plan",







]