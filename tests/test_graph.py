from processpdf_agent.clients import Clients
from processpdf_agent.config import load_settings
from processpdf_agent.graph import build_graph


print("=" * 60)
print("🚀 PROCESSPDF GRAPH TEST")
print("=" * 60)

# 1. Load API settings from .env
settings = load_settings()

print("✅ Settings loaded")

# 2. Create external API clients
print("🔧 Initializing clients...")
clients = Clients(settings)

print("✅ Clients initialized")

# 3. Build the complete LangGraph pipeline
print("🔗 Building ProcessPDF graph...")

graph = build_graph(
    clients,
    settings
)

print("✅ Graph compiled successfully")

print("\n" + "=" * 60)
print("🎯 GRAPH READY")
print("=" * 60)

print(graph)

print("\n✅ All ProcessPDF nodes are connected.")
print("Ready for the next test.")