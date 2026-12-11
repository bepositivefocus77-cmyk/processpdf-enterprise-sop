from __future__ import annotations

import hashlib
import json
import logging
import shutil
import uuid
from pathlib import Path
from typing import Any

import traceback
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

from processpdf_agent.clients import Clients
from processpdf_agent.config import load_settings
from processpdf_agent.graph import build_graph

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CACHE_INDEX_PATH = Path("outputs/cache_index.json")

settings = load_settings()
clients = Clients(settings)
workflow_graph = build_graph(clients, settings)

app = FastAPI(
    title="ProcessPDF Enterprise SOP & Training API",
    version="1.1.0",
    description="Generate citation-backed Enterprise SOPs from internal documents or topics.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TopicRequest(BaseModel):
    topic: str
    query: str = ""
    company_name: str = ""
    doc_id: str = ""
    doc_version: str = ""
    brand_color: str = ""


def _load_cache() -> dict[str, dict[str, Any]]:
    if not CACHE_INDEX_PATH.exists():
        return {}
    try:
        return json.loads(CACHE_INDEX_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_cache(cache: dict[str, dict[str, Any]]) -> None:
    CACHE_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_INDEX_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")


def _get_cached_response(cache_key: str) -> dict[str, Any] | None:
    cache = _load_cache()
    entry = cache.get(cache_key)
    if not entry:
        return None
    pdf_file = Path(settings.assets_dir).resolve() / entry.get("pdf_filename", "")
    if not pdf_file.exists():
        return None
    cached_copy = dict(entry)
    cached_copy["cached"] = True
    return cached_copy


def _store_cached_response(cache_key: str, response_payload: dict[str, Any]) -> None:
    cache = _load_cache()
    cache[cache_key] = response_payload
    _save_cache(cache)


def _format_response(result: dict[str, Any], source_type: str) -> dict[str, Any]:
    pdf_path_str = result.get("final_pdf_path") or result.get("pdf_path") or ""
    if not pdf_path_str:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Pipeline finished without producing a PDF.",
                "errors": result.get("errors", []),
            },
        )

    pdf_file = Path(pdf_path_str)
    tutorial_json = result.get("tutorial_json") or {}

    return {
        "status": "completed",
        "cached": False,
        "source_type": source_type,
        "title": tutorial_json.get("topic") or result.get("topic"),
        "pdf_filename": pdf_file.name,
        "download_url": f"/api/v1/files/{pdf_file.name}",
        "quality_score": result.get("quality_score"),
        "step_count": len(tutorial_json.get("steps") or []),
        "errors": result.get("errors", []),
    }


@app.get("/", response_class=HTMLResponse)
def serve_ui() -> HTMLResponse:
    html_file = Path("frontend/index.html")
    if not html_file.exists():
        return HTMLResponse("<h1>ProcessPDF API Running</h1><p>Open <a href='/docs'>/docs</a></p>")
    return HTMLResponse(html_file.read_text(encoding="utf-8"))



@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    tb_lines = traceback.format_exc().strip().splitlines()
    last_trace = " | ".join(tb_lines[-4:]) if tb_lines else str(exc)
    logger.exception("Unhandled server error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": f"{type(exc).__name__}: {exc}", "trace": last_trace},
    )

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "model": settings.groq_model}


@app.post("/api/v1/generate-sop")
async def generate_sop(
    files: list[UploadFile] = File(...),
    topic: str = Form(""),
    query: str = Form("Convert into a standardized, step-by-step Enterprise SOP with prerequisites, tips, common mistakes, and verification steps."),
    company_name: str = Form(""),
    doc_id: str = Form(""),
    doc_version: str = Form(""),
    brand_color: str = Form(""),
) -> dict[str, Any]:
    if not files:
        raise HTTPException(status_code=400, detail="At least one document file is required.")

    saved_paths: list[str] = []
    batch_id = uuid.uuid4().hex[:8]
    hasher = hashlib.sha256()

    for upload in files:
        orig_name = Path(upload.filename or "document").name
        ext = Path(orig_name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            )

        dest_path = UPLOAD_DIR / f"{batch_id}_{orig_name}"
        content_bytes = await upload.read()
        hasher.update(content_bytes)
        dest_path.write_bytes(content_bytes)
        saved_paths.append(str(dest_path.resolve()))

    resolved_topic = topic.strip() or f"SOP Guide: {Path(saved_paths[0]).stem.split('_', 1)[-1]}"
    clean_query = query.strip()
    branding_sig = f"{company_name.strip()}|{doc_id.strip()}|{doc_version.strip()}|{brand_color.strip()}"
    hasher.update(f"|{resolved_topic}|{clean_query}|{branding_sig}".encode("utf-8"))
    cache_key = f"doc:{hasher.hexdigest()}"

    cached = _get_cached_response(cache_key)
    if cached:
        logger.info("Cache hit for %s", cache_key)
        return cached

    initial_state = {
        "source_type": "document",
        "branding": {"company_name": company_name.strip(), "doc_id": doc_id.strip(), "doc_version": doc_version.strip(), "brand_color": brand_color.strip()},
        "file_paths": saved_paths,
        "topic": resolved_topic,
        "query": clean_query,
        "user_request": f"{resolved_topic}. {clean_query}" if clean_query else resolved_topic,
        "refine_attempts": 0,
        "errors": [],
    }

    try:
        result = workflow_graph.invoke(initial_state)
        payload = _format_response(result, source_type="document")
        _store_cached_response(cache_key, payload)
        return payload
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("SOP generation failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/v1/generate-topic")
def generate_topic(payload: TopicRequest) -> dict[str, Any]:
    topic = payload.topic.strip()
    query = payload.query.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")

    branding_sig = f"{payload.company_name.strip().lower()}|{payload.doc_id.strip().lower()}|{payload.doc_version.strip().lower()}|{payload.brand_color.strip().lower()}"
    cache_key = "topic:" + hashlib.sha256(f"{topic.lower()}|{query.lower()}|{branding_sig}".encode("utf-8")).hexdigest()
    cached = _get_cached_response(cache_key)
    if cached:
        logger.info("Cache hit for %s", cache_key)
        return cached

    initial_state = {
        "source_type": "topic",
        "branding": {"company_name": payload.company_name.strip(), "doc_id": payload.doc_id.strip(), "doc_version": payload.doc_version.strip(), "brand_color": payload.brand_color.strip()},
        "file_paths": [],
        "topic": topic,
        "query": query,
        "user_request": f"{topic}. {query}" if query else topic,
        "refine_attempts": 0,
        "errors": [],
    }

    try:
        result = workflow_graph.invoke(initial_state)
        resp = _format_response(result, source_type="topic")
        _store_cached_response(cache_key, resp)
        return resp
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Topic generation failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/v1/files/{filename}")
def download_generated_pdf(filename: str, inline: bool = False) -> FileResponse:
    safe_name = Path(filename).name
    target = Path(settings.assets_dir).resolve() / safe_name
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Generated PDF not found.")

    disposition = "inline" if inline else "attachment"
    return FileResponse(
        path=str(target),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'{disposition}; filename="{safe_name}"',
            "Content-Security-Policy": "frame-ancestors 'self'",
        },
    )


@app.get("/api/v1/history")
def list_generated_files() -> list[dict[str, Any]]:
    out_dir = Path(settings.assets_dir).resolve()
    if not out_dir.exists():
        return []
    pdfs = sorted(out_dir.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [
        {
            "filename": p.name,
            "download_url": f"/api/v1/files/{p.name}",
            "size_kb": round(p.stat().st_size / 1024, 1),
        }
        for p in pdfs[:20]
    ]


@app.delete("/api/v1/files/{filename}")
def delete_generated_pdf(filename: str) -> dict[str, Any]:
    safe_name = Path(filename).name
    target = Path(settings.assets_dir).resolve() / safe_name
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Generated PDF not found.")

    target.unlink()

    cache = _load_cache()
    cleaned_cache = {k: v for k, v in cache.items() if v.get("pdf_filename") != safe_name}
    if len(cleaned_cache) != len(cache):
        _save_cache(cleaned_cache)

    return {"status": "deleted", "pdf_filename": safe_name}


@app.delete("/api/v1/cache")
def clear_response_cache() -> dict[str, Any]:
    cache = _load_cache()
    count = len(cache)
    _save_cache({})
    return {"status": "cleared", "entries_removed": count}



SAMPLES_DIR = Path("samples")


@app.get("/api/v1/samples")
def list_sample_files() -> list[dict[str, Any]]:
    if not SAMPLES_DIR.exists():
        return []
    pdfs = sorted(SAMPLES_DIR.glob("*.pdf"))
    return [
        {
            "filename": p.name,
            "label": p.stem.replace("_", " "),
            "preview_url": f"/api/v1/samples/{p.name}?inline=1",
            "download_url": f"/api/v1/samples/{p.name}",
            "size_kb": round(p.stat().st_size / 1024, 1),
        }
        for p in pdfs
    ]


@app.get("/api/v1/samples/{filename}")
def get_sample_pdf(filename: str, inline: bool = False) -> FileResponse:
    safe_name = Path(filename).name
    target = SAMPLES_DIR.resolve() / safe_name
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Sample PDF not found.")

    disposition = "inline" if inline else "attachment"
    return FileResponse(
        path=str(target),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'{disposition}; filename="{safe_name}"',
            "Content-Security-Policy": "frame-ancestors 'self'",
        },
    )



