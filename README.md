# ProcessPDF AI — fixed & wired end-to-end

This is the minimum upgrade to your `pdf_generator.ipynb` notebook that makes
it a real, runnable pipeline instead of a set of disconnected, individually
tested cells.

## What was actually broken, and what changed

| # | Problem in the notebook | Fix in this code |
|---|---|---|
| 1 | Final compiled graph stopped at `tutorial_writer -> END`. Quality, refiner, visual, PDF nodes existed but were never wired in. | `processpdf_agent/graph.py` wires **every** node into one `StateGraph`, with a real `add_conditional_edges` loop: `tutorial_quality` → pass → `visual_agent`; fail (attempts left) → `tutorial_refiner` → back to `tutorial_quality`; fail (attempts exhausted) → proceed anyway so it can't hang forever. |
| 2 | `build_process_pdf()` was called with a hand-typed `tutorial_data` dict — the PDF never reflected the AI's actual output. | `tutorial_writer_node` / `tutorial_refiner_node` now return structured `tutorial_json`, and `pdf_builder.build_process_pdf()` consumes that directly. |
| 3 | Diagrams were hardcoded matplotlib code specific to "CrewAI orchestrator" etc. | `diagrams.py` asks the LLM for a small generic `{nodes, edges}` spec per visual and renders it with one generic auto-layout renderer — works for any topic. |
| 4 | Secrets entered via `getpass()` inside the notebook. | `config.py` loads everything from a `.env` file (see `.env.example`), so it can run as a script / service. |
| 5 | No dedup — every re-run re-embedded and re-inserted the same content into a shared Pinecone namespace. | `pinecone_store_node` uses a deterministic `content_hash()` as each vector's id, so re-running on the same source is an idempotent upsert, not a duplicate. |
| + | No retry logic anywhere; one API hiccup killed the whole run. | `clients.py` wraps every external call (Groq, Gemini, Serper, Pinecone, YouTube) with `tenacity` retry/backoff. |
| + | Fully sequential web + YouTube fetching. | `web_research_node` / `youtube_learning_node` now fetch in parallel with `ThreadPoolExecutor`. |

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in GROQ_API_KEY, GOOGLE_API_KEY, SERPER_API_KEY, PINECONE_API_KEY
python main.py --topic "Explain CrewAI Agent, Task, and Crew with a simple example"
```

## Verify it without any API keys

`tests/test_pipeline.py` substitutes a `FakeClients` object with deterministic
canned responses (no network calls) and runs the **real** compiled graph end
to end. It proves:

- the graph actually reaches the PDF stage (not just `tutorial_writer`)
- the quality → refine → quality loop actually loops on a failing score and
  proceeds once it passes
- the PDF is built from the refined `tutorial_json`, not a hardcoded dict
- the generic diagram renderer produces a real PNG for any topic
- Pinecone vector ids are stable across repeated runs (dedup)

```bash
python tests/test_pipeline.py
```

## What is still out of scope for "minimum upgrade"

These are real gaps but weren't blocking correctness, so left for a follow-up:
- No CLI/Streamlit front end (you already do this well for MPLAD WATCH — natural next step).
- No observability/tracing (LangSmith would slot in cleanly).
- Chunking is still word-based, not token-aware.
- No automated retry-with-backoff test coverage (tenacity itself is well-tested upstream; only the wiring was verified here).
