import os

from processpdf_agent.clients import Clients
from processpdf_agent.config import load_settings
from processpdf_agent.graph import build_graph

from youtube_loader import load_youtube_transcript
from youtube_bridge import create_youtube_source


YOUTUBE_URL = "https://youtu.be/BVP1EDKb6_g"

QUERY = """
Create a beginner-friendly educational tutorial from this YouTube video.
Explain the concepts clearly with examples, important differences,
a simple summary, and suitable visuals.
"""


def main():
    print("=" * 70)
    print("🎥 PROCESSPDF — YOUTUBE → PDF PIPELINE TEST")
    print("=" * 70)

    # ---------------------------------------------------------
    # STEP 1: Load settings
    # ---------------------------------------------------------
    print("\n1️⃣ Loading settings...")

    settings = load_settings()

    print("✅ Settings loaded")

    # ---------------------------------------------------------
    # STEP 2: Initialize clients
    # ---------------------------------------------------------
    print("\n2️⃣ Initializing ProcessPDF clients...")

    clients = Clients(settings)

    print("✅ Clients initialized")

    # ---------------------------------------------------------
    # STEP 3: Fetch YouTube transcript
    # ---------------------------------------------------------
    print("\n3️⃣ Fetching YouTube transcript...")

    result = load_youtube_transcript(YOUTUBE_URL)

    transcript = result["transcript"]

    print(f"✅ Transcript fetched")
    print(f"   Characters: {len(transcript)}")

    # ---------------------------------------------------------
    # STEP 4: Convert transcript into ProcessPDF source
    # ---------------------------------------------------------
    print("\n4️⃣ Creating ProcessPDF YouTube source...")

    youtube_source = create_youtube_source(
        YOUTUBE_URL,
        transcript
    )

    print("✅ YouTube source created")
    print(f"   Source type: {youtube_source['source_type']}")
    print(f"   Video ID: {youtube_source['video_id']}")

    # ---------------------------------------------------------
    # STEP 5: Build graph
    # ---------------------------------------------------------
    print("\n5️⃣ Building ProcessPDF graph...")

    graph = build_graph(
        clients,
        settings
    )

    print("✅ Graph compiled")

    # ---------------------------------------------------------
    # STEP 6: Prepare initial state
    # ---------------------------------------------------------
    print("\n6️⃣ Preparing initial state...")

    initial_state = {
    "source_type": "youtube",
    "youtube_url": YOUTUBE_URL,
    "query": QUERY,
    }

    print("✅ Initial state prepared")

    # ---------------------------------------------------------
    # STEP 7: Run graph
    # ---------------------------------------------------------
    print("\n7️⃣ Running ProcessPDF graph...")
    print("-" * 70)

    result = graph.invoke(initial_state)

    print("-" * 70)
    print("✅ GRAPH EXECUTION COMPLETED")

    # ---------------------------------------------------------
    # STEP 8: Show final result
    # ---------------------------------------------------------
    print("\n8️⃣ FINAL RESULT")
    print("=" * 70)

    if isinstance(result, dict):

        print("\nAvailable state fields:")

        for key in result.keys():
            print(f"   • {key}")

        # Try to display PDF path
        pdf_path = result.get("pdf_path")

        if pdf_path:
            print("\n📄 PDF CREATED:")
            print(pdf_path)

        else:
            print("\n⚠️ No pdf_path found in final state.")

    else:
        print("\nFinal result:")
        print(result)


if __name__ == "__main__":
    main()