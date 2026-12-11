from processpdf_agent.clients import Clients
from processpdf_agent.config import load_settings
from processpdf_agent.graph import build_graph


# ============================================================
# CONFIGURATION
# ============================================================

YOUTUBE_URL = "https://youtu.be/BVP1EDKb6_g"

OUTPUT_FILE = "YouTube_Linear_vs_Logistic_Regression.pdf"


# ============================================================
# INITIALIZE
# ============================================================

print("=" * 70)
print("🎥 YOUTUBE → PROCESSPDF FULL PIPELINE")
print("=" * 70)

print("\n⚙️ Loading settings...")
settings = load_settings()

print("✅ Settings loaded")

print("\n🔧 Initializing API clients...")
clients = Clients(settings)

print("✅ Clients initialized")

print("\n🔗 Building ProcessPDF graph...")
graph = build_graph(clients, settings)

print("✅ Graph compiled")


# ============================================================
# INITIAL STATE
# ============================================================

initial_state = {
    "user_request": (
        "Create a beginner-friendly tutorial explaining "
        "the difference between Linear Regression and Logistic Regression."
    ),

    "youtube_url": YOUTUBE_URL,

    "source_type": "youtube",

    "raw_text": "",

    "youtube_transcript": "",

    "sources": [],

    "research": [],

    "retrieved_context": [],

    "tutorial": {},

    "tutorial_quality": {},

    "visual_plan": {},

    "generated_visuals": [],

    "image_paths": [],

    "output_file": OUTPUT_FILE,

    "attempt": 0,
}


# ============================================================
# RUN GRAPH
# ============================================================

print("\n" + "=" * 70)
print("🚀 STARTING FULL PIPELINE")
print("=" * 70)

try:

    result = graph.invoke(initial_state)

    print("\n" + "=" * 70)
    print("🎉 PROCESSPDF PIPELINE COMPLETED")
    print("=" * 70)

    print("\nReturned state keys:")

    for key in result.keys():
        print(f"  ✅ {key}")

    print("\n")


    # ========================================================
    # SHOW PDF RESULT
    # ========================================================

    pdf_path = result.get("pdf_path")

    if pdf_path:
        print("=" * 70)
        print("📄 PDF GENERATED")
        print("=" * 70)
        print(f"Location: {pdf_path}")
    else:
        print("⚠️ PDF path was not returned by the pipeline.")

    print("\n")


    # ========================================================
    # SHOW VISUALS
    # ========================================================

    visuals = result.get("generated_visuals", [])

    print("=" * 70)
    print("🎨 GENERATED VISUALS")
    print("=" * 70)

    print(f"Total visuals: {len(visuals)}")

    for visual in visuals:
        print(
            f"  Step {visual.get('step_number')} "
            f"→ {visual.get('type')} "
            f"→ {visual.get('status')}"
        )

    print("\n")


    # ========================================================
    # SHOW QUALITY RESULT
    # ========================================================

    quality = result.get("tutorial_quality")

    if quality:

        print("=" * 70)
        print("📊 TUTORIAL QUALITY")
        print("=" * 70)

        print(quality)

    print("\n✅ DONE")


except Exception as e:

    print("\n" + "=" * 70)
    print("❌ PIPELINE FAILED")
    print("=" * 70)

    print(type(e).__name__)
    print(e)

    raise