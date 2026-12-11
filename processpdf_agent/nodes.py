from pathlib import Path

"""

ProcessPDF AI

LangGraph nodes for the educational PDF generation pipeline.

Pipeline:

    Source Input

        â†“

    Planner

        â†“

    Web Research

        â†“

    Tutorial Writer

        â†“

    Tutorial Quality

        â†“

    Tutorial Refiner (if needed)

        â†“

    Visual Agent

        â†“

    Visual Generation

        â†“

    PDF Builder

Important:

- All step-level sources are verified against actual Serper results.

- The LLM receives source indexes, not permission to invent URLs.

- Each tutorial step is guaranteed to have a source when research results

  are available.

"""

import json

import logging

from typing import Any

from .clients import Clients

from .config import Settings

from .pdf import build_process_pdf

from .document_loader import load_documents

from .utils import extract_json

from .visuals.planner import create_visual_plan

logger = logging.getLogger(__name__)

# ============================================================

# GENERIC HELPERS

# ============================================================

def _clean_list(value: Any) -> list:

    """

    Convert a value into a clean list.

    Supports:

    - list

    - tuple

    - string

    - None

    """

    if value is None:

        return []

    if isinstance(value, list):

        return value

    if isinstance(value, tuple):

        return list(value)

    if isinstance(value, str):

        text = value.strip()

        if not text:

            return []

        return [text]

    return [value]

def _verified_sources(

    results: list[dict[str, Any]],

) -> list[dict[str, str]]:

    """

    Extract unique, valid sources from researched web results.

    Only URLs that actually came from the research stage are allowed.

    This prevents the LLM from inventing source URLs.

    """

    verified = []

    seen_urls = set()

    for item in results or []:

        if not isinstance(item, dict):

            continue

        url = str(item.get("url", "") or "").strip()

        if not url:

            continue

        if url in seen_urls:

            continue

        seen_urls.add(url)

        verified.append(

            {

                "title": str(

                    item.get("title", "") or ""

                ).strip(),

                "url": url,

            }

        )

    return verified

def _normalize_steps(

    raw_steps: Any,

    results: list[dict[str, Any]],

) -> list[dict[str, Any]]:

    """

    Normalize tutorial steps and attach a verified source to every step.

    Source selection priority:

    1. Existing verified source URL

    2. source_index from the LLM

    3. Deterministic round-robin fallback

    This guarantees that a step never contains an invented URL.

    """

    verified_sources = _verified_sources(results)[:12]

    source_by_url = {

        source["url"]: source

        for source in verified_sources

    }

    clean_steps = []

    for index, raw_step in enumerate(

        _clean_list(raw_steps),

        start=1,

    ):

        if not isinstance(raw_step, dict):

            continue

        # ----------------------------------------------------

        # Try existing source first

        # ----------------------------------------------------

        selected_source = {

            "title": "",

            "url": "",

        }

        existing_source = raw_step.get("source")

        if isinstance(existing_source, dict):

            existing_url = str(

                existing_source.get("url", "") or ""

            ).strip()

            if existing_url in source_by_url:

                selected_source = source_by_url[

                    existing_url

                ]

        # ----------------------------------------------------

        # Try source_index

        # ----------------------------------------------------

        if not selected_source["url"]:

            source_index = raw_step.get(

                "source_index",

                0,

            )

            try:

                source_index = int(source_index)

            except (TypeError, ValueError):

                source_index = 0

            if (

                source_index >= 1

                and source_index <= len(verified_sources)

            ):

                selected_source = verified_sources[

                    source_index - 1

                ]

        # ----------------------------------------------------

        # Deterministic fallback

        # ----------------------------------------------------

        if (

            not selected_source["url"]

            and verified_sources

        ):

            selected_source = verified_sources[

                (index - 1) % len(verified_sources)

            ]

        clean_step = {

            "number": index,

            "title": str(

                raw_step.get("title", "")

                or f"Step {index}"

            ).strip(),

            "explanation": str(

                raw_step.get("explanation", "")

                or ""

            ).strip(),

            "key_points": _clean_list(

                raw_step.get("key_points")

            ),

            "examples": _clean_list(

                raw_step.get("examples")

            ),

            "formula": str(

                raw_step.get("formula", "")

                or ""

            ).strip(),

            "code": str(

                raw_step.get("code", "")

                or ""

            ),

            "code_language": str(

                raw_step.get("code_language", "")

                or "text"

            ).strip(),

            "tips": _clean_list(

                raw_step.get("tips")

            ),

            "common_mistakes": _clean_list(

                raw_step.get("common_mistakes")

            ),

            "source": selected_source,

        }

        clean_steps.append(clean_step)

    return clean_steps

def _normalize_tutorial_sources(

    tutorial_sources: Any,

    steps: list[dict[str, Any]],

    results: list[dict[str, Any]],

) -> list[dict[str, str]]:

    """

    Build the final Sources & References list.

    Sources are accepted only if they exist in the actual research results.

    Step sources are also added to the final source list so that every

    source displayed under a step is represented in the final references.

    """

    researched_sources = _verified_sources(results)

    researched_by_url = {

        source["url"]: source

        for source in researched_sources

    }

    candidates = []

    # First use sources selected by the tutorial writer/refiner.

    for source in _clean_list(tutorial_sources):

        if isinstance(source, dict):

            candidates.append(source)

    # Then make sure every step source is included.

    for step in steps:

        source = step.get("source")

        if isinstance(source, dict):

            candidates.append(source)

    clean_sources = []

    seen_urls = set()

    for candidate in candidates:

        url = str(

            candidate.get("url", "") or ""

        ).strip()

        if not url:

            continue

        if url not in researched_by_url:

            continue

        if url in seen_urls:

            continue

        seen_urls.add(url)

        clean_sources.append(

            researched_by_url[url]

        )

    # If the LLM selected nothing, use researched sources.

    if not clean_sources:

        clean_sources = researched_sources[:8]

    return clean_sources[:8]

def _fallback_tutorial(

    topic: str,

    query: str,

) -> dict[str, Any]:

    """

    Minimal fallback tutorial.

    """

    return {

        "title": topic,

        "introduction": (

            f"This tutorial explains {topic} "

            "in a beginner-friendly step-by-step format."

        ),

        "learning_objectives": [

            f"Understand the fundamentals of {topic}.",

            f"Learn the main concepts of {topic}.",

            f"Apply {topic} using practical examples.",

        ],

        "prerequisites": [

            "Basic computer knowledge",

            "Basic programming or technical knowledge",

        ],

        "steps": [

            {

                "number": 1,

                "title": f"Introduction to {topic}",

                "explanation": (

                    f"Start by understanding what {topic} "

                    "means and why it is important."

                ),

                "key_points": [],

                "examples": [],

                "formula": "",

                "code": "",

                "code_language": "",

                "tips": [],

                "common_mistakes": [],

                "source": {

                    "title": "",

                    "url": "",

                },

            },

            {

                "number": 2,

                "title": f"Core Concepts of {topic}",

                "explanation": (

                    f"Learn the major concepts and components "

                    f"used in {topic}."

                ),

                "key_points": [],

                "examples": [],

                "formula": "",

                "code": "",

                "code_language": "",

                "tips": [],

                "common_mistakes": [],

                "source": {

                    "title": "",

                    "url": "",

                },

            },

            {

                "number": 3,

                "title": f"Practical Application of {topic}",

                "explanation": (

                    f"Apply the basic ideas of {topic} "

                    "using a practical example."

                ),

                "key_points": [],

                "examples": [],

                "formula": "",

                "code": "",

                "code_language": "",

                "tips": [],

                "common_mistakes": [],

                "source": {

                    "title": "",

                    "url": "",

                },

            },

        ],

        "use_cases": [],

        "advantages": [],

        "limitations": [],

        "practice_questions": [],

        "summary": (

            f"{topic} can be understood effectively by "

            "learning the concepts step by step and applying "

            "them through examples."

        ),

        "sources": [],

    }

# ============================================================

# SOURCE INPUT

# ============================================================

def source_input_node(

    state: dict[str, Any],

) -> dict[str, Any]:

    """

    Prepare and validate the source input.

    """

    topic = str(

        state.get("topic", "")

    ).strip()

    query = str(

        state.get("query", "")

    ).strip()

    source_type = str(

        state.get("source_type", "topic")

    ).strip()

    logger.info(

        "Source input received | type=%s | topic=%s",

        source_type,

        topic,

    )

    if not topic:

        raise ValueError(

            "Topic cannot be empty."

        )

    return {

        "source_type": source_type,

        "topic": topic,

        "query": query,

        "user_request": (

            f"{topic}. {query}"

            if query

            else topic

        ),

    }

# ============================================================

# PLANNER

# ============================================================

def planner_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Create a research plan.

    """

    topic = state["topic"]

    query = state.get("query", "")

    prompt = f"""

You are the research planner for an educational PDF generator.

Topic:

{topic}

User learning request:

{query or "Create a complete beginner-friendly tutorial."}

Create a research plan for a high-quality educational tutorial.

Return ONLY valid JSON.

Required structure:

{{

  "research_queries": [

    "search query 1",

    "search query 2",

    "search query 3",

    "search query 4",

    "search query 5"

  ],

  "learning_steps": [

    "step 1",

    "step 2",

    "step 3"

  ],

  "important_concepts": [

    "concept 1",

    "concept 2"

  ]

}}

Rules:

- Generate useful web-search queries.

- Prefer authoritative educational sources.

- Prefer official documentation, universities, recognized

  educational organizations, textbooks, and reputable technical sources.

- Cover fundamentals, important concepts, practical examples,

  algorithms/formulas where applicable, applications,

  advantages, and limitations.

- Do not invent URLs.

"""

    try:

        response = clients.groq_invoke(

            prompt=prompt,

            system_prompt=(

                "You are a precise educational research planner. "

                "Return valid JSON only."

            ),

            temperature=0.1,

            max_tokens=3000,

        )

        plan = extract_json(response)

        if not isinstance(plan, dict):

            raise ValueError(

                "Planner response was not a JSON object."

            )

        search_queries = _clean_list(

            plan.get("research_queries")

            or plan.get("search_queries")

        )

        if not search_queries:

            search_queries = [

                f"{topic} beginner tutorial",

                f"{topic} fundamentals concepts",

                f"{topic} examples explained",

                f"{topic} applications advantages limitations",

                f"{topic} official documentation",

            ]

        search_queries = [

            str(query).strip()

            for query in search_queries

            if str(query).strip()

        ]

        search_queries = search_queries[

            : settings.max_search_queries

        ]

        logger.info(

            "Planner generated %d research queries",

            len(search_queries),

        )

        return {

            "search_queries": search_queries,

            "learning_steps": _clean_list(

                plan.get("learning_steps")

            ),

            "important_concepts": _clean_list(

                plan.get("important_concepts")

            ),

        }

    except Exception as exc:

        logger.warning(

            "Planner failed, using fallback plan: %s",

            exc,

        )

        fallback_queries = [

            f"{topic} beginner tutorial",

            f"{topic} fundamentals",

            f"{topic} examples",

            f"{topic} applications",

            f"{topic} advantages limitations",

        ]

        return {

            "search_queries": fallback_queries[

                : settings.max_search_queries

            ],

            "learning_steps": [],

            "important_concepts": [],

            "errors": state.get("errors", [])

            + [

                f"Planner fallback used: {exc}"

            ],

        }

# ============================================================

# WEB RESEARCH

# ============================================================

def web_research_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Research the topic using Serper.

    """

    search_queries = state.get(

        "search_queries",

        [],

    )

    topic = state["topic"]

    all_results = []

    seen_urls = set()

    for search_query in search_queries:

        search_query = str(

            search_query

        ).strip()

        if not search_query:

            continue

        try:

            results = clients.research_web(

                search_query,

                settings.max_results_per_query,

            )

            for result in results:

                url = str(

                    result.get("url", "")

                ).strip()

                if not url:

                    continue

                if url in seen_urls:

                    continue

                seen_urls.add(url)

                all_results.append(

                    {

                        "title": str(

                            result.get("title", "")

                        ).strip(),

                        "url": url,

                        "snippet": str(

                            result.get("snippet", "")

                        ).strip(),

                        "content": str(

                            result.get(

                                "content",

                                result.get(

                                    "snippet",

                                    "",

                                ),

                            )

                            or ""

                        ).strip(),

                        "query": search_query,

                        "topic": topic,

                    }

                )

        except Exception as exc:

            logger.warning(

                "Research query failed: %s | %s",

                search_query,

                exc,

            )

    logger.info(

        "Web research completed | %d unique sources",

        len(all_results),

    )

    return {

        "web_results": all_results[:20],

    }

# ============================================================

# TUTORIAL WRITER

# ============================================================

def tutorial_writer_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Generate the tutorial from researched material.

    Important:

    The LLM selects source_index values.

    Python converts those indexes into verified URLs.

    """

    topic = state["topic"]

    query = state.get("query", "")

    results = state.get("web_results", [])

    if not results:

        logger.warning(

            "No web research results available."

        )

        tutorial = _fallback_tutorial(

            topic,

            query,

        )

        return {

            "tutorial_json": tutorial,

        }

    # Only sources with actual URLs can be referenced.

    research_results = [

        item

        for item in results

        if isinstance(item, dict)

        and str(

            item.get("url", "") or ""

        ).strip()

    ]

    research_blocks = []

    for index, item in enumerate(

        research_results[:12],

        start=1,

    ):

        research_blocks.append(

            f"""

SOURCE {index}

Title: {item.get("title", "")}

URL: {item.get("url", "")}

Content/Snippet:

{item.get("content", "") or item.get("snippet", "")}

"""

        )

    research_material = "\n".join(

        research_blocks

    )

    prompt = f"""

You are an expert educational tutorial writer.

Create a complete, beginner-friendly educational tutorial.

Topic:

{topic}

User request:

{query or "Explain the topic step by step for a beginner."}

Use the research material below.

IMPORTANT SOURCE RULES:

- Every tutorial step MUST have a source_index.

- source_index is a 1-based number referring to SOURCE 1,

  SOURCE 2, etc.

- Choose the source that best supports that step.

- You may reuse a source for multiple steps.

- NEVER create or invent a URL.

- NEVER write a URL yourself.

- Only select source_index values from the supplied sources.

- The Python application will convert source_index into

  the verified source URL.

- Do not omit source_index.

Create 6-10 meaningful learning steps.

The tutorial should feel like a clean textbook/tutorial.

Include:

- Introduction

- Learning objectives

- Prerequisites

- Step-by-step explanation

- Key points

- Examples

- Formulas where applicable

- Code where applicable

- Tips

- Common mistakes

- Use cases

- Advantages

- Limitations

- Practice questions

- Summary

- Sources

Return ONLY valid JSON.

Required structure:

{{

  "title": "Tutorial title",

  "introduction": "Introduction",

  "learning_objectives": [

    "objective 1",

    "objective 2"

  ],

  "prerequisites": [

    "prerequisite 1"

  ],

  "steps": [

    {{

      "number": 1,

      "title": "Step title",

      "explanation": "Detailed explanation",

      "key_points": [

        "point 1",

        "point 2"

      ],

      "examples": [

        "example 1"

      ],

      "formula": "",

      "code": "",

      "code_language": "",

      "tips": [

        "tip 1"

      ],

      "common_mistakes": [

        "mistake 1"

      ],

      "source_index": 1

    }}

  ],

  "use_cases": [

    "use case 1"

  ],

  "advantages": [

    "advantage 1"

  ],

  "limitations": [

    "limitation 1"

  ],

  "practice_questions": [

    "question 1"

  ],

  "summary": "Summary",

  "sources": []

}}

The final "sources" array may contain source_index values or

source objects, but do not invent URLs.

RESEARCH MATERIAL:

{research_material}

"""

    try:

        response = clients.groq_invoke(

            prompt=prompt,

            system_prompt=(

                "You are an expert technical educator. "

                "Produce accurate, structured JSON. "

                "Never invent sources."

            ),

            temperature=0.2,

            max_tokens=9000,

        )

        tutorial = extract_json(response)

        if not isinstance(tutorial, dict):

            raise ValueError(

                "Tutorial writer did not return a JSON object."

            )

        raw_steps = tutorial.get(

            "steps",

            [],

        )

        clean_steps = _normalize_steps(

            raw_steps,

            results,

        )

        # Ensure every step source also appears in final references.

        clean_sources = _normalize_tutorial_sources(

            tutorial.get("sources", []),

            clean_steps,

            results,

        )

        tutorial["steps"] = clean_steps

        tutorial["sources"] = clean_sources

        tutorial.setdefault(

            "title",

            topic,

        )

        tutorial.setdefault(

            "introduction",

            "",

        )

        tutorial.setdefault(

            "learning_objectives",

            [],

        )

        tutorial.setdefault(

            "prerequisites",

            [],

        )

        tutorial.setdefault(

            "use_cases",

            [],

        )

        tutorial.setdefault(

            "advantages",

            [],

        )

        tutorial.setdefault(

            "limitations",

            [],

        )

        tutorial.setdefault(

            "practice_questions",

            [],

        )

        tutorial.setdefault(

            "summary",

            "",

        )

        logger.info(

            "Tutorial generated with %d steps",

            len(clean_steps),

        )

        return {

            "tutorial_json": tutorial,

        }

    except Exception as exc:

        logger.exception(

            "Tutorial writer failed."

        )

        fallback = _fallback_tutorial(

            topic,

            query,

        )

        fallback["steps"] = _normalize_steps(

            fallback.get("steps", []),

            results,

        )

        fallback["sources"] = _normalize_tutorial_sources(

            [],

            fallback["steps"],

            results,

        )

        return {

            "tutorial_json": fallback,

            "errors": state.get("errors", [])

            + [

                f"Tutorial writer fallback used: {exc}"

            ],

        }

# ============================================================

# TUTORIAL QUALITY

# ============================================================

def tutorial_quality_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Check the generated tutorial.

    Source coverage is now a hard quality requirement:

    every step must have a verified source.

    """

    tutorial = state.get(

        "tutorial_json",

        {},

    )

    if not isinstance(tutorial, dict):

        tutorial = {}

    steps = tutorial.get(

        "steps",

        [],

    )

    sources = tutorial.get(

        "sources",

        [],

    )

    score = 0

    feedback = []

    # --------------------------------------------------------

    # Steps

    # --------------------------------------------------------

    if len(steps) >= 6:

        score += 30

    elif len(steps) >= 4:

        score += 20

    elif len(steps) >= 2:

        score += 10

    else:

        feedback.append(

            "Tutorial needs more meaningful learning steps."

        )

    # --------------------------------------------------------

    # Introduction

    # --------------------------------------------------------

    if str(

        tutorial.get("introduction", "")

    ).strip():

        score += 15

    else:

        feedback.append(

            "Add a clear introduction."

        )

    # --------------------------------------------------------

    # Objectives

    # --------------------------------------------------------

    objectives = tutorial.get(

        "learning_objectives",

        [],

    )

    if len(

        _clean_list(objectives)

    ) >= 2:

        score += 15

    else:

        feedback.append(

            "Add clear learning objectives."

        )

    # --------------------------------------------------------

    # Examples

    # --------------------------------------------------------

    example_count = 0

    for step in steps:

        if not isinstance(step, dict):

            continue

        example_count += len(

            _clean_list(

                step.get("examples")

            )

        )

    if example_count >= 2:

        score += 15

    elif example_count >= 1:

        score += 8

    else:

        feedback.append(

            "Add practical examples."

        )

    # --------------------------------------------------------

    # Practice

    # --------------------------------------------------------

    practice_questions = tutorial.get(

        "practice_questions",

        [],

    )

    if len(

        _clean_list(practice_questions)

    ) >= 3:

        score += 10

    else:

        feedback.append(

            "Add at least three practice questions."

        )

    # --------------------------------------------------------

    # Final sources

    # --------------------------------------------------------

    if len(

        _clean_list(sources)

    ) >= 1:

        score += 5

    else:

        feedback.append(

            "Add verified sources."

        )

    # --------------------------------------------------------

    # Step-level source coverage

    # --------------------------------------------------------

    steps_with_sources = 0

    for step in steps:

        if not isinstance(step, dict):

            continue

        source = step.get(

            "source",

            {},

        )

        if (

            isinstance(source, dict)

            and str(

                source.get("url", "") or ""

            ).strip()

        ):

            steps_with_sources += 1

    if steps:

        if steps_with_sources == len(steps):

            score += 10

        elif steps_with_sources > 0:

            score += 5

            feedback.append(

                f"Only {steps_with_sources}/{len(steps)} "

                "steps have sources. Every step needs a source."

            )

        else:

            feedback.append(

                "Every tutorial step must contain a verified source."

            )

    score = min(

        score,

        100,

    )

    source_requirement_met = (

        not steps

        or steps_with_sources == len(steps)

    )

    passed = (

        score >= settings.quality_pass_score

        and source_requirement_met

    )

    quality_feedback = (

        "Tutorial passed quality review."

        if passed and not feedback

        else " ".join(feedback)

    )

    logger.info(

        "Tutorial quality score: %d/100 | passed=%s | "

        "step sources=%d/%d",

        score,

        passed,

        steps_with_sources,

        len(steps),

    )

    return {

        "quality_score": score,

        "quality_passed": passed,

        "quality_feedback": quality_feedback,

    }

# ============================================================

# QUALITY ROUTER

# ============================================================

def _quality_router(

    state: dict[str, Any],

) -> str:

    """

    Decide whether to refine or continue.

    """

    if state.get(

        "quality_passed",

        False,

    ):

        return "visual_agent"

    attempts = int(

        state.get(

            "refine_attempts",

            0,

        )

    )

    # Allow configured number of refinement attempts.

    # If attempts are exhausted, continue instead of looping forever.

    max_attempts = int(

        state.get(

            "_max_refine_attempts",

            2,

        )

    )

    if attempts >= max_attempts:

        logger.warning(

            "Maximum refinement attempts reached."

        )

        return "visual_agent"

    return "tutorial_refiner"

# ============================================================

# TUTORIAL REFINER

# ============================================================

def tutorial_refiner_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Improve the tutorial according to quality feedback.

    Important:

    Source URLs are never trusted directly from the LLM.

    After refinement, Python restores/validates all source links

    against the original research results.

    """

    tutorial = state.get(

        "tutorial_json",

        {},

    )

    feedback = state.get(

        "quality_feedback",

        "",

    )

    results = state.get(

        "web_results",

        [],

    )

    attempt = int(

        state.get(

            "refine_attempts",

            0,

        )

    ) + 1

    prompt = f"""

You are a senior educational content editor.

Improve the tutorial below according to the quality feedback.

QUALITY FEEDBACK:

{feedback}

IMPORTANT:

- Preserve the educational structure.

- Improve clarity and completeness.

- Keep 6-10 meaningful steps.

- Add examples where useful.

- Improve formulas and code where appropriate.

- Add practice questions.

- Do NOT invent sources.

- Do NOT invent URLs.

- Preserve every existing step's source object when possible.

- Do not remove step-level source information.

- Do not replace verified source URLs with new URLs.

Return ONLY valid JSON.

CURRENT TUTORIAL:

{json.dumps(tutorial, ensure_ascii=False, indent=2)}

"""

    try:

        response = clients.groq_invoke(

            prompt=prompt,

            system_prompt=(

                "You are a strict educational editor. "

                "Produce accurate, structured JSON."

            ),

            temperature=0.2,

            max_tokens=9000,

        )

        refined = extract_json(response)

        if not isinstance(refined, dict):

            raise ValueError(

                "Refined tutorial was not a JSON object."

            )

        raw_steps = refined.get("steps", [])

        clean_steps = _normalize_steps(

            raw_steps,

            results,

        )

        clean_sources = _normalize_tutorial_sources(

            refined.get("sources", []),

            clean_steps,

            results,

        )

        refined["steps"] = clean_steps

        refined["sources"] = clean_sources

        logger.info(

            "Tutorial refined | attempt %d",

            attempt,

        )

        return {

            "tutorial_json": refined,

            "refine_attempts": attempt,

        }

    except Exception as exc:

        logger.warning(

            "Tutorial refinement failed: %s",

            exc,

        )

        return {

            "refine_attempts": attempt,

            "errors": state.get("errors", [])

            + [

                f"Tutorial refiner failed: {exc}"

            ],

        }

# ============================================================

# VISUAL AGENT & GENERATION

# ============================================================

def visual_agent_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Decide which educational visual belongs to each tutorial step.

    """

    tutorial = state.get("tutorial_json", {})

    visual_plan = create_visual_plan(tutorial)

    logger.info(

        "Visual plan created with %d planned visuals",

        len(visual_plan.get("visuals", [])),

    )

    return {

        "visual_plan": visual_plan

    }

def visual_generation_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Generate the actual educational visuals.

    """

    visual_plan = state.get("visual_plan", {})

    logger.info(

        "Generating %d educational visuals",

        len(visual_plan.get("visuals", [])),

    )

    # This will eventually contain generated visual paths.

    image_paths = {}

    # For the first version, visuals will be drawn directly

    # by pdf_builder.py.

    for visual in visual_plan.get("visuals", []):

        step_number = visual.get("step_number")

        if step_number:

            image_paths[int(step_number)] = visual.get(

                "visual_type",

                "concept",

            )

    logger.info(

        "Educational visual specifications generated: %d",

        len(image_paths),

    )

    return {

        "image_paths": image_paths

    }

# ============================================================

# PDF BUILDER

# ============================================================

# ============================================================

# PDF BUILDER

# ============================================================

def pdf_builder_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Build the PDF document.

    """
    tutorial = dict(state.get("tutorial_json") or {})
    if state.get("source_type") == "document" or state.get("file_paths"):
        tutorial["_sop_mode"] = True
        if state.get("branding"):
            tutorial["_branding"] = state["branding"]
        tutorial["_source_files"] = [Path(p).name for p in (state.get("file_paths") or [])]

    if state.get("branding"):
        tutorial["_branding"] = state["branding"]
    image_paths = state.get("image_paths", {})

    topic = state.get("topic", "Tutorial")

    try:

        pdf_path = build_process_pdf(

            tutorial=tutorial,

            topic=topic,

            image_paths=image_paths,

            visual_plan=state.get("visual_plan", {}),

            output_dir=settings.assets_dir,

        )

        logger.info(

            "PDF successfully created: %s",

            pdf_path,

        )

        return {

            "pdf_path": pdf_path,

            "final_pdf_path": pdf_path,

        }

    except Exception as exc:

        logger.exception("PDF builder failed.")

        return {

            "errors": state.get("errors", [])

            + [

                f"PDF builder failed: {exc}"

            ],

        }

def _source_router(state: dict[str, Any]) -> str:

    """Route document uploads to document_ingestion and topics to planner."""

    if state.get("source_type") == "document" or state.get("file_paths"):

        return "document_ingestion"

    return "planner"

def document_ingestion_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """Ingest uploaded enterprise documents into grounded source chunks."""

    file_paths = state.get("file_paths") or []

    chunks = load_documents(file_paths)

    if not chunks:

        return {

            "web_results": [],

            "errors": state.get("errors", [])

            + ["No readable text extracted from uploaded documents."],

        }

    return {

        "web_results": chunks,

        "retrieved_knowledge": chunks,

    }

def reference_enricher_node(

    state: dict[str, Any],

    clients: Clients,

    settings: Settings,

) -> dict[str, Any]:

    """

    Attach a verified topic-related external website link to every step

    while preserving internal document citations (doc_reference).

    """

    from concurrent.futures import ThreadPoolExecutor

    tutorial = dict(state.get("tutorial_json") or {})

    steps = tutorial.get("steps") or []

    topic = str(state.get("topic") or tutorial.get("topic") or "").strip()

    if not steps or not hasattr(clients, "research_web"):

        return {"tutorial_json": tutorial}

    def _fetch_step_link(idx_step: tuple[int, dict[str, Any]]) -> tuple[int, dict[str, str] | None]:

        idx, step = idx_step

        existing_src = step.get("source")

        # Preserve existing internal file:// citation in doc_reference

        if isinstance(existing_src, dict):

            raw_url = str(existing_src.get("url") or "").strip()

            if raw_url.startswith("file://") and not step.get("doc_reference"):

                step["doc_reference"] = str(existing_src.get("title") or "").strip()

            elif raw_url.startswith(("http://", "https://")):

                return idx, existing_src

        step_title = str(step.get("title") or "").strip()

        if not step_title:

            return idx, None

        query = f"{topic} {step_title} official guide documentation".strip()

        try:

            hits = clients.search_web(query, num_results=2) or []

            for hit in hits:

                url = str(hit.get("url") or hit.get("link") or "").strip()

                title = str(hit.get("title") or step_title).strip()

                if url.startswith(("http://", "https://")):

                    return idx, {"title": title, "url": url}

        except Exception as exc:

            logger.warning("Reference link lookup failed for step %d: %s", idx + 1, exc)

        return idx, None

    indexed_steps = [(i, dict(s)) for i, s in enumerate(steps) if isinstance(s, dict)]

    with ThreadPoolExecutor(max_workers=min(5, max(1, len(indexed_steps)))) as pool:

        for idx, web_src in pool.map(_fetch_step_link, indexed_steps):

            step_copy = indexed_steps[idx][1]

            if web_src:

                step_copy["source"] = web_src

                step_copy["source_title"] = web_src["title"]

                step_copy["source_url"] = web_src["url"]

            indexed_steps[idx] = (idx, step_copy)

    tutorial["steps"] = [s for _, s in indexed_steps]

    logger.info("Reference enricher attached web links to %d steps", len(tutorial["steps"]))

    return {"tutorial_json": tutorial}

def build_nodes(clients, settings):

    """

    Build ProcessPDF LangGraph nodes.

    Some nodes only need state, while agent/API nodes

    also receive clients and settings.

    """

    return {

        "source_input": lambda state: source_input_node(state),

        "document_ingestion": lambda state: document_ingestion_node(

            state,

            clients,

            settings,

        ),

        "_source_router": _source_router,

        "planner": lambda state: planner_node(

            state,

            clients,

            settings,

        ),

        "web_research": lambda state: web_research_node(

            state,

            clients,

            settings,

        ),

        "tutorial_writer": lambda state: tutorial_writer_node(

            state,

            clients,

            settings,

        ),

        "tutorial_quality": lambda state: tutorial_quality_node(

            state,

            clients,

            settings,

        ),

        "tutorial_refiner": lambda state: tutorial_refiner_node(

            state,

            clients,

            settings,

        ),

        "reference_enricher": lambda state: reference_enricher_node(

            state,

            clients,

            settings,

        ),

        "visual_agent": lambda state: visual_agent_node(

            state,

            clients,

            settings,

        ),

        "visual_generation": lambda state: visual_generation_node(

            state,

            clients,

            settings,

        ),

        "pdf_builder": lambda state: pdf_builder_node(

    state,

    clients,

    settings,

),

        "_quality_router": _quality_router,

    }
