from langgraph.graph import StateGraph, START, END

from .state import ProcessPDFState
from .nodes import build_nodes


def build_graph(clients, settings):
    """
    ProcessPDF educational tutorial pipeline.

    Topic + Query
        ↓
    Planner
        ↓
    Web Research
        ↓
    Tutorial Writer
        ↓
    Tutorial Quality
        ↓
    Tutorial Refiner (if needed)
        ↓
    Visual Agent
        ↓
    Visual Generation
        ↓
    PDF Builder
        ↓
    END
    """

    node_fns = build_nodes(clients, settings)

    quality_router = node_fns.pop("_quality_router")
    source_router = node_fns.pop("_source_router")

    workflow = StateGraph(ProcessPDFState)

    # ---------------------------------------------------------
    # Register nodes
    # ---------------------------------------------------------

    for name, fn in node_fns.items():
        workflow.add_node(name, fn)

    # ---------------------------------------------------------
    # Main pipeline
    # ---------------------------------------------------------

    workflow.add_edge(START, "source_input")

    workflow.add_conditional_edges(
        "source_input",
        source_router,
        {
            "document_ingestion": "document_ingestion",
            "planner": "planner",
        },
    )

    workflow.add_edge(
        "document_ingestion",
        "tutorial_writer",
    )

    workflow.add_edge(
        "planner",
        "web_research",
    )

    workflow.add_edge(
        "web_research",
        "tutorial_writer",
    )

    workflow.add_edge(
        "tutorial_writer",
        "tutorial_quality",
    )

    # ---------------------------------------------------------
    # Quality routing
    # ---------------------------------------------------------

    workflow.add_conditional_edges(
        "tutorial_quality",
        quality_router,
        {
            "visual_agent": "reference_enricher",
            "tutorial_refiner": "tutorial_refiner",
        },
    )

    # Refiner returns to quality checking
    workflow.add_edge(
        "tutorial_refiner",
        "tutorial_quality",
    )

    # ---------------------------------------------------------
    # Visual pipeline
    # ---------------------------------------------------------

    workflow.add_edge(
        "reference_enricher",
        "visual_agent",
    )

    workflow.add_edge(
        "visual_agent",
        "visual_generation",
    )

    workflow.add_edge(
        "visual_generation",
        "pdf_builder",
    )

    # ---------------------------------------------------------
    # Finish
    # ---------------------------------------------------------

    workflow.add_edge(
        "pdf_builder",
        END,
    )

    return workflow.compile()