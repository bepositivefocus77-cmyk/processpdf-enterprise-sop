"""
ProcessPDF AI
Main entry point.

Usage:

    python main.py --topic "Deep Learning"

    python main.py --topic "Linear Regression" \
        --query "Explain it for a beginner with examples, formulas, advantages and limitations"
"""

import argparse
import logging
import sys

from processpdf_agent.config import load_settings
from processpdf_agent.clients import Clients
from processpdf_agent.graph import build_graph


logger = logging.getLogger(__name__)


def parse_arguments():
    """Read command-line arguments."""

    parser = argparse.ArgumentParser(
        description="ProcessPDF AI - Generate educational learning PDFs"
    )

    parser.add_argument(
        "--topic",
        type=str,
        default="",
        help="Main topic or SOP title",
    )

    parser.add_argument(
        "--file",
        action="append",
        default=[],
        help="Path to an enterprise document (.pdf, .docx, .txt, .md). Can be repeated.",
    )

    parser.add_argument(
        "--query",
        type=str,
        default="",
        help="Optional learning goal or specific question",
    )

    return parser.parse_args()


def main():
    """Run the ProcessPDF pipeline."""

    args = parse_arguments()

    topic = args.topic.strip()
    query = args.query.strip()
    file_paths = [f.strip() for f in (args.file or []) if f.strip()]

    if not topic and not file_paths:
        print("Error: provide either --topic or at least one --file.")
        sys.exit(1)

    if not topic and file_paths:
        from pathlib import Path as _P
        topic = f"SOP Guide: {_P(file_paths[0]).stem}"

    try:

        # ----------------------------------------------------
        # Load configuration
        # ----------------------------------------------------

        settings = load_settings()

        # ----------------------------------------------------
        # Initialize API clients
        # ----------------------------------------------------

        clients = Clients(settings)

        # ----------------------------------------------------
        # Build LangGraph workflow
        # ----------------------------------------------------

        graph = build_graph(
            clients,
            settings,
        )

        # ----------------------------------------------------
        # Initial pipeline state
        # ----------------------------------------------------

        source_type = "document" if file_paths else "topic"
        initial_state = {
            "source_type": source_type,
            "file_paths": file_paths,
            "topic": topic,
            "query": query,
            "user_request": (
                f"{topic}. {query}"
                if query
                else topic
            ),
            "refine_attempts": 0,
            "errors": [],
        }

        # ----------------------------------------------------
        # Start
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("PROCESSPDF AI")
        print("=" * 70)
        print(f"Topic : {topic}")

        if query:
            print(f"Query : {query}")

        print("=" * 70)
        print()

        logger.info(
            "Starting ProcessPDF pipeline"
        )

        # ----------------------------------------------------
        # Execute graph
        # ----------------------------------------------------

        result = graph.invoke(
            initial_state
        )

        # ----------------------------------------------------
        # Get PDF path
        # ----------------------------------------------------

        pdf_path = (
            result.get("final_pdf_path")
            or result.get("pdf_path")
        )

        # ----------------------------------------------------
        # Success
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("PROCESSPDF COMPLETED")
        print("=" * 70)

        if pdf_path:

            print()
            print("PDF created successfully:")
            print(pdf_path)

        else:

            print()
            print(
                "Pipeline completed, but no PDF path was returned."
            )

        # ----------------------------------------------------
        # Quality information
        # ----------------------------------------------------

        quality_score = result.get(
            "quality_score"
        )

        if quality_score is not None:

            print()
            print(
                f"Tutorial quality score: "
                f"{quality_score}"
            )

        # ----------------------------------------------------
        # Warnings / errors
        # ----------------------------------------------------

        errors = result.get(
            "errors",
            [],
        )

        if errors:

            print()
            print("Warnings / Errors:")

            for error in errors:

                print(
                    f"- {error}"
                )

        print()
        print("=" * 70)

        logger.info(
            "ProcessPDF pipeline finished"
        )

    except KeyboardInterrupt:

        print()
        print("ProcessPDF stopped by user.")
        sys.exit(1)

    except Exception as exc:

        logger.exception(
            "ProcessPDF pipeline failed"
        )

        print()
        print("=" * 70)
        print("PROCESSPDF FAILED")
        print("=" * 70)
        print()
        print(f"Error: {exc}")
        print()

        sys.exit(1)


if __name__ == "__main__":
    main()