from processpdf_agent.config import load_settings
from processpdf_agent.clients import Clients
from processpdf_agent.graph import build_graph


YOUTUBE_URL = "https://youtu.be/BVP1EDKb6_g"


print("=" * 60)
print("🎥 YOUTUBE → PROCESSPDF FULL PIPELINE")
print("=" * 60)


# ---------------------------------------------------------
# 1. Load settings
# ---------------------------------------------------------

print("\n⚙️ Loading settings...")

settings = load_settings()

print("✅ Settings loaded")


# ---------------------------------------------------------
# 2. Initialize API clients
# ---------------------------------------------------------

print("\n🔧 Initializing clients...")

clients = Clients(settings)

print("✅ Clients initialized")


# ---------------------------------------------------------
# 3. Build complete ProcessPDF graph
# ---------------------------------------------------------

print("\n🔗 Building ProcessPDF graph...")

graph = build_graph(clients, settings)

print("✅ Graph compiled")


# ---------------------------------------------------------
# 4. Initial state
# ---------------------------------------------------------

initial_state = {
    "user_request": (
        "Create a beginner-friendly tutorial explaining "
        "the difference between Linear Regression and "
        "Logistic Regression."
    ),

    "source_type": "youtube",

    "source_url": YOUTUBE_URL,

    "raw_text": "",

    "youtube_url": YOUTUBE_URL,
}


# ---------------------------------------------------------
# 5. Run graph
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("🚀 STARTING FULL PIPELINE")
print("=" * 60)

try:

    result = graph.invoke(initial_state)

    print("\n" + "=" * 60)
    print("🎉 PIPELINE COMPLETED")
    print("=" * 60)

    print("\nReturned state keys:")

    for key in result.keys():
        print(f"  ✅ {key}")

    # -----------------------------------------------------
    # Show PDF path
    # -----------------------------------------------------

    pdf_path = result.get("pdf_path")

    if pdf_path:
        print("\n📄 PDF GENERATED:")
        print(pdf_path)
    else:
        print("\n⚠️ PDF path was not returned.")

    # -----------------------------------------------------
    # Show tutorial
    # -----------------------------------------------------

    tutorial = result.get("tutorial")

    if tutorial:
        print("\n📚 Tutorial generated successfully.")

    # -----------------------------------------------------
    # Show visuals
    # -----------------------------------------------------

    visuals = result.get("generated_visuals", [])

    print(f"\n🎨 Visuals generated/prepared: {len(visuals)}")

except Exception as e:

    print("\n" + "=" * 60)
    print("❌ PIPELINE FAILED")
    print("=" * 60)

    print(type(e).__name__)
    print(e)

    raise