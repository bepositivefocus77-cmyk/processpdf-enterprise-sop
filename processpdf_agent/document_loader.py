from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pymupdf
from docx import Document

logger = logging.getLogger(__name__)


def load_documents(file_paths: list[str]) -> list[dict[str, Any]]:
    """
    Parse uploaded enterprise documents (.pdf, .docx, .txt, .md) into
    page/section-level chunks with verifiable source citations.
    """
    chunks: list[dict[str, Any]] = []

    for raw_path in file_paths or []:
        path = Path(raw_path).expanduser().resolve()
        if not path.exists() or not path.is_file():
            logger.warning("Document not found, skipping: %s", raw_path)
            continue

        suffix = path.suffix.lower()
        filename = path.name

        try:
            if suffix == ".pdf":
                with pymupdf.open(path) as doc:
                    for page_idx, page in enumerate(doc, start=1):
                        text = page.get_text("text").strip()
                        if text:
                            chunks.append(
                                {
                                    "title": f"{filename} (Page {page_idx})",
                                    "url": f"file:///{path.as_posix()}#page={page_idx}",
                                    "source_file": filename,
                                    "page": page_idx,
                                    "snippet": text[:400],
                                    "content": text,
                                }
                            )

            elif suffix == ".docx":
                doc = Document(str(path))
                paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
                # Group into ~1500-char sections so citations stay granular
                section_num = 1
                buf: list[str] = []
                buf_len = 0
                for para in paragraphs:
                    buf.append(para)
                    buf_len += len(para)
                    if buf_len >= 1500:
                        joined = "\n".join(buf)
                        chunks.append(
                            {
                                "title": f"{filename} (Section {section_num})",
                                "url": f"file:///{path.as_posix()}#section={section_num}",
                                "source_file": filename,
                                "page": section_num,
                                "snippet": joined[:400],
                                "content": joined,
                            }
                        )
                        section_num += 1
                        buf, buf_len = [], 0
                if buf:
                    joined = "\n".join(buf)
                    chunks.append(
                        {
                            "title": f"{filename} (Section {section_num})",
                            "url": f"file:///{path.as_posix()}#section={section_num}",
                            "source_file": filename,
                            "page": section_num,
                            "snippet": joined[:400],
                            "content": joined,
                        }
                    )

            elif suffix in {".txt", ".md"}:
                text = path.read_text(encoding="utf-8", errors="replace").strip()
                if text:
                    chunks.append(
                        {
                            "title": f"{filename} (Section 1)",
                            "url": f"file:///{path.as_posix()}#section=1",
                            "source_file": filename,
                            "page": 1,
                            "snippet": text[:400],
                            "content": text,
                        }
                    )
            else:
                logger.warning("Unsupported document format skipped: %s", filename)

        except Exception as exc:
            logger.exception("Failed to parse document %s: %s", filename, exc)

    logger.info("Document ingestion completed | %d chunks extracted", len(chunks))
    return chunks
