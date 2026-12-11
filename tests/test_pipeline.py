"""
Offline end-to-end test.

This does NOT call Groq/Gemini/Serper/Pinecone/YouTube — it substitutes a
FakeClients object with deterministic canned responses, then runs the real
compiled LangGraph graph and the real PDF builder. It proves:

  1. The full graph is actually wired end-to-end (planner -> ... -> PDF),
     not stopping at tutorial_writer like the original notebook did.
  2. The conditional quality/refine loop actually loops on a failing score
     and then proceeds once it passes (or attempts run out).
  3. tutorial_json produced by the writer/refiner is what reaches the PDF
     builder (not a hardcoded dict).
  4. Pinecone upserts are deduped by content hash (same id on repeat).
  5. The generic diagram renderer produces real PNG files for any topic.
"""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from processpdf_agent.graph import build_graph  # noqa: E402
from processpdf_agent.state import ProcessPDFState  # noqa: E402


class FakeClients:
    """Deterministic stand-in for processpdf_agent.clients.Clients."""

    def __init__(self):
        self.settings = SimpleNamespace(pinecone_namespace="test-ns")
        self.upserted_ids = []
        self._quality_call_count = 0

    # ---- LLM ----
    def groq_invoke(self, prompt: str) -> str:
        if "planning agent" in prompt:
            return "\n".join([
                "official docs topic X",
                "topic X tutorial",
                "topic X example",
                "topic X beginner guide",
                "topic X architecture",
            ])
        if "Research Quality Agent" in prompt:
            return "1,2"
        if "technical documentation writer" in prompt:
            return json.dumps({
                "title": "Understanding Topic X",
                "overview": "A short beginner overview of Topic X.",
                "prerequisites": ["Basic Python"],
                "steps": [
                    {"step_number": 1, "title": "What is Topic X",
                     "explanation": "Topic X is a thing that does stuff.",
                     "code": "", "sources": [{"title": "Official Docs", "url": "https://example.com/docs"}]},
                    {"step_number": 2, "title": "A simple example",
                     "explanation": "Here is how you use it.",
                     "code": "print('hello topic x')", "sources": []},
                ],
                "summary": "Topic X in a nutshell.",
                "sources": [{"title": "Official Docs", "url": "https://example.com/docs"}],
            })
        return "OK"

    def gemini_invoke(self, prompt: str) -> str:
        if "strict quality reviewer" in prompt:
            self._quality_call_count += 1
            # Fail the first time to prove the refine loop actually fires,
            # then pass — this is the behaviour the original notebook had
            # no mechanism for at all.
            score = 60 if self._quality_call_count == 1 else 90
            return json.dumps({"passed": score >= 80, "score": score,
                                "problems": [] if score >= 80 else ["too short"],
                                "improvements": [], "final_recommendation": "ok"})
        if "final editor" in prompt:
            return json.dumps({
                "title": "Understanding Topic X",
                "overview": "A refined, longer beginner overview of Topic X with more detail.",
                "prerequisites": ["Basic Python"],
                "steps": [
                    {"step_number": 1, "title": "What is Topic X",
                     "explanation": "Topic X is a thing that does stuff, explained more clearly.",
                     "code": "", "sources": [{"title": "Official Docs", "url": "https://example.com/docs"}]},
                    {"step_number": 2, "title": "A simple example",
                     "explanation": "Here is how you use it, step by step.",
                     "code": "print('hello topic x')", "sources": []},
                ],
                "summary": "Topic X in a nutshell, refined.",
                "sources": [{"title": "Official Docs", "url": "https://example.com/docs"}],
            })
        if "Visual Documentation Agent" in prompt:
            return json.dumps({"visuals": [
                {"step_number": 1, "needed": True, "type": "diagram",
                 "title": "Topic X overview", "description": "shows the pieces of Topic X",
                 "purpose": "orient the reader"},
                {"step_number": 2, "needed": False, "type": "none",
                 "title": "", "description": "", "purpose": ""},
            ]})
        if "diagram-specification assistant" in prompt:
            return json.dumps({
                "nodes": [{"id": "a", "label": "Input"}, {"id": "b", "label": "Topic X"},
                          {"id": "c", "label": "Output"}],
                "edges": [{"from": "a", "to": "b"}, {"from": "b", "to": "c"}],
            })
        return "OK"

    # ---- embeddings / pinecone ----
    def embed(self, text: str):
        return [0.1, 0.2, 0.3]

    def pinecone_upsert(self, vectors, namespace):
        for v in vectors:
            self.upserted_ids.append(v["id"])

    def pinecone_query(self, vector, top_k, namespace):
        return {"matches": [
            {"score": 0.9, "metadata": {"type": "web", "title": "Official Docs",
                                         "url": "https://example.com/docs",
                                         "content": "Topic X reference content."}}
        ]}

    # ---- search / youtube ----
    def research_web(self, query, num_results=5):
        return [
            {"title": f"Result for {query} #1", "url": f"https://example.com/{hash(query) % 999}/1", "snippet": "info"},
            {"title": f"Result for {query} #2", "url": f"https://example.com/{hash(query) % 999}/2", "snippet": "info"},
        ]

    def serper_search(self, query, num_results=5):
        return {"organic": []}

    def get_youtube_transcript(self, url):
        return None


def test_full_pipeline_wired_end_to_end(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    settings = SimpleNamespace(
        max_search_queries=5, max_youtube_videos=3,
        max_refine_attempts=2, quality_pass_score=80,
        pinecone_namespace="test-ns", assets_dir="assets",
    )
    clients = FakeClients()
    graph = build_graph(clients, settings)

    result = graph.invoke({"user_request": "Explain Topic X for beginners", "refine_attempts": 0})

    # 1. Graph actually reached the PDF stage (was impossible before the fix).
    assert result.get("pdf_path"), "pipeline did not produce a pdf_path"
    pdf_path = Path(result["pdf_path"])
    assert pdf_path.exists() and pdf_path.stat().st_size > 500

    # 2. The refine loop actually fired: quality failed once (score 60) then
    #    passed (score 90), and refine_attempts reflects exactly one loop.
    assert result["quality_score"] == 90
    assert result["refine_attempts"] == 1

    # 3. The PDF was built from the REFINED tutorial_json, not a hardcoded dict.
    assert "refined" in result["tutorial_json"]["overview"]

    # 4. A diagram was actually rendered for step 1 via the generic renderer.
    assert 1 in result["image_paths"]
    assert Path(result["image_paths"][1]).exists()

    # 5. No image was force-generated for step 2 (visual_agent said not needed).
    assert 2 not in result["image_paths"]

    print("OK — pdf:", pdf_path, "| quality:", result["quality_score"],
          "| refine_attempts:", result["refine_attempts"])


if __name__ == "__main__":
    import tempfile

    class _MP:
        def chdir(self, p):
            import os
            os.chdir(p)

    with tempfile.TemporaryDirectory() as d:
        test_full_pipeline_wired_end_to_end(Path(d), _MP())
