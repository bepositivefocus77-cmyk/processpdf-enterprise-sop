from typing import TypedDict, List, Dict, Any, Optional


class ProcessPDFState(TypedDict, total=False):

    # User input
    user_request: str
    topic: str
    query: str

    # Source
    source_type: str
    source_url: str
    raw_text: str

    # YouTube
    youtube_url: str
    youtube_video_id: str
    youtube_transcript: str

    # Research
    research_results: List[Dict[str, Any]]
    research_quality: Dict[str, Any]

    # Knowledge
    combined_knowledge: str
    retrieved_context: str

    # Tutorial
    tutorial: Dict[str, Any]
    tutorial_quality: Dict[str, Any]
    refinement_attempts: int

    # Visuals
    visual_plan: Any
    generated_visuals: List[Dict[str, Any]]

    # PDF
    pdf_path: Optional[str]