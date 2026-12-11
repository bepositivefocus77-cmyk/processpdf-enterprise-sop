from typing import Any, TypedDict


class ProcessPDFState(TypedDict, total=False):
    # ---------------------------------------------------------
    # Input
    # ---------------------------------------------------------

    source_type: str
    file_paths: list[str]
    topic: str
    query: str
    user_request: str

    # ---------------------------------------------------------
    # Research
    # ---------------------------------------------------------

    search_queries: list[str]
    web_results: list[dict[str, Any]]
    retrieved_knowledge: list[dict[str, Any]]

    # ---------------------------------------------------------
    # Tutorial
    # ---------------------------------------------------------

    tutorial_json: dict[str, Any]

    quality_score: int
    quality_passed: bool
    quality_feedback: str
    refine_attempts: int

    # ---------------------------------------------------------
    # Visuals
    # ---------------------------------------------------------

    visual_plan: dict[str, Any]
    generated_visuals: list[dict[str, Any]]
    image_paths: dict[int, str]

    # ---------------------------------------------------------
    # PDF
    # ---------------------------------------------------------

    pdf_path: str
    final_pdf_path: str

    # ---------------------------------------------------------
    # Errors
    # ---------------------------------------------------------

    errors: list[str]