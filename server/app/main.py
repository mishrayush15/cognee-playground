from __future__ import annotations

import asyncio
from typing import Callable, Coroutine

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import state
from .models import (
    ForgetRequest,
    GraphPreview,
    ImproveRequest,
    Job,
    JobResponse,
    NoteRequest,
    RecallRequest,
    RecallResponse,
    RepositoryRequest,
    WebsiteRequest,
)
from .services import cognee_memory
from .services.github import fetch_public_repository, parse_repo_url
from .services.parsers import extract_document_text, extract_image_text, extract_website_text

app = FastAPI(title="CodeAtlas API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "CodeAtlas API",
        "jobs": len(state.jobs),
        "activities": len(state.activities),
    }


@app.post("/api/remember/note", response_model=JobResponse)
async def remember_note(payload: NoteRequest, background_tasks: BackgroundTasks):
    job = state.create_job("note", payload.title, payload.dataset)
    background_tasks.add_task(
        run_job,
        job.id,
        lambda: _remember_text_job(
            job.id,
            payload.dataset,
            "note",
            payload.title,
            payload.content,
            {"title": payload.title},
        ),
    )
    return JobResponse(job_id=job.id, status_url=f"/api/jobs/{job.id}")


@app.post("/api/remember/document", response_model=JobResponse)
async def remember_document(background_tasks: BackgroundTasks, file: UploadFile = File(...), dataset: str = "codeatlas:default"):
    data = await file.read()
    filename = file.filename or "document"
    job = state.create_job("document", filename, dataset)
    background_tasks.add_task(run_job, job.id, lambda: _document_job(job.id, dataset, filename, data))
    return JobResponse(job_id=job.id, status_url=f"/api/jobs/{job.id}")


@app.post("/api/remember/image", response_model=JobResponse)
async def remember_image(background_tasks: BackgroundTasks, file: UploadFile = File(...), dataset: str = "codeatlas:default"):
    data = await file.read()
    filename = file.filename or "image"
    job = state.create_job("image", filename, dataset)
    background_tasks.add_task(run_job, job.id, lambda: _image_job(job.id, dataset, filename, data))
    return JobResponse(job_id=job.id, status_url=f"/api/jobs/{job.id}")


@app.post("/api/remember/website", response_model=JobResponse)
async def remember_website(payload: WebsiteRequest, background_tasks: BackgroundTasks):
    job = state.create_job("website", str(payload.url), payload.dataset)
    background_tasks.add_task(run_job, job.id, lambda: _website_job(job.id, payload.dataset, str(payload.url)))
    return JobResponse(job_id=job.id, status_url=f"/api/jobs/{job.id}")


@app.post("/api/repositories/connect", response_model=JobResponse)
async def connect_repository(payload: RepositoryRequest, background_tasks: BackgroundTasks):
    try:
        repo = parse_repo_url(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    dataset = payload.dataset or repo.dataset
    job = state.create_job("repository", repo.label, dataset)
    background_tasks.add_task(run_job, job.id, lambda: _repository_job(job.id, dataset, repo))
    return JobResponse(job_id=job.id, status_url=f"/api/jobs/{job.id}")


@app.post("/api/chat/recall", response_model=RecallResponse)
async def chat_recall(payload: RecallRequest):
    try:
        results = await cognee_memory.recall(payload.dataset, payload.question, payload.session_id, payload.top_k)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Cognee recall failed: {exc}") from exc
    raw_results = [cognee_memory.serialize_cognee_result(item) for item in results]
    answer = "\n\n".join(cognee_memory.result_text(item) for item in results[:3]) or "No memory matched that question yet."
    state.add_activity("recall", payload.question, "Recalled project memory through Cognee", payload.dataset, metadata={"results": len(raw_results)})
    state.add_graph_source(payload.dataset, "question", payload.question, [answer[:80]])
    return RecallResponse(answer=answer, raw_results=raw_results, dataset=payload.dataset)


@app.post("/api/memory/improve")
async def improve_memory(payload: ImproveRequest):
    try:
        result = await cognee_memory.improve(payload.dataset, payload.build_global_context_index)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Cognee improve failed: {exc}") from exc
    state.add_activity("improve", "Memory improved", "Cognee enrichment completed", payload.dataset)
    return {"status": "completed", "dataset": payload.dataset, "result": str(result)}


@app.post("/api/memory/forget")
async def forget_memory(payload: ForgetRequest):
    try:
        result = await cognee_memory.forget(payload.dataset, payload.everything, payload.memory_only)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Cognee forget failed: {exc}") from exc
    state.add_activity("forget", "Forget requested", payload.reason or "Removed memory scope through Cognee", payload.dataset)
    return {"status": "completed", "dataset": payload.dataset, "result": result}


@app.get("/api/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    job = state.jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/activity")
async def get_activity():
    return {
        "activities": state.activities,
        "jobs": sorted(state.jobs.values(), key=lambda item: item.created_at, reverse=True)[:25],
    }


@app.get("/api/graph/preview", response_model=GraphPreview)
async def graph_preview():
    preview = state.get_graph_preview()
    if not preview.nodes:
        state.add_graph_source("codeatlas:default", "system", "CodeAtlas memory", ["remember", "recall", "improve", "forget"])
    return state.get_graph_preview()


async def run_job(job_id: str, factory: Callable[[], Coroutine]):
    try:
        state.update_job(job_id, status="running", progress=10, detail="Preparing source content")
        result = await factory()
        state.update_job(job_id, status="completed", progress=100, detail="Stored in Cognee memory", result=result)
    except Exception as exc:
        state.update_job(job_id, status="failed", error=str(exc), detail="Job failed")
        job = state.jobs[job_id]
        state.add_activity(state.kind_to_activity(job.kind), job.title, str(exc), job.dataset, "failed")


async def _remember_text_job(job_id: str, dataset: str, source_type: str, source: str, content: str, metadata: dict):
    state.update_job(job_id, progress=45, detail="Sending content to Cognee remember")
    await cognee_memory.remember_text(dataset, source_type, source, content, metadata)
    state.add_activity("remember", source, f"Remembered {source_type} in Cognee", dataset, metadata=metadata)
    state.add_graph_source(dataset, source_type, source, _keywords(content))
    return {"characters": len(content), **metadata}


async def _document_job(job_id: str, dataset: str, filename: str, data: bytes):
    text = await asyncio.to_thread(extract_document_text, filename, data)
    if not text:
        raise ValueError("No text could be extracted from document")
    result = await _remember_text_job(job_id, dataset, "document", filename, text, {"filename": filename, "bytes": len(data)})
    state.add_activity("document", filename, "Document parsed and remembered", dataset, metadata=result)
    return result


async def _image_job(job_id: str, dataset: str, filename: str, data: bytes):
    state.update_job(job_id, progress=30, detail="Extracting image text with Gemini vision")
    text = await asyncio.to_thread(extract_image_text, filename, data)
    result = await _remember_text_job(job_id, dataset, "image", filename, text, {"filename": filename, "bytes": len(data), "ocr": "gemini"})
    state.add_activity("image", filename, "Image OCR text remembered", dataset, metadata=result)
    return result


async def _website_job(job_id: str, dataset: str, url: str):
    title, text = await extract_website_text(url)
    if not text:
        raise ValueError("No readable text found at URL")
    result = await _remember_text_job(job_id, dataset, "website", url, text, {"title": title, "url": url})
    state.add_activity("website", title, "Website content remembered", dataset, metadata=result)
    return result


async def _repository_job(job_id: str, dataset: str, repo):
    state.update_job(job_id, progress=25, detail="Fetching public GitHub repository")
    content, metadata = await fetch_public_repository(repo)
    result = await _remember_text_job(job_id, dataset, "repository", repo.label, content, metadata)
    state.update_job(job_id, progress=82, detail="Improving repository memory")
    try:
        await cognee_memory.improve(dataset)
    except Exception as exc:
        metadata["improve_warning"] = str(exc)
    state.add_activity("repository", repo.label, "Public repository indexed", dataset, metadata=metadata)
    return {**result, **metadata}


def _keywords(content: str) -> list[str]:
    words = []
    for token in content.replace("/", " ").replace("_", " ").replace("-", " ").split():
        cleaned = "".join(char for char in token if char.isalnum())
        if len(cleaned) > 4 and cleaned.lower() not in {"source", "content", "project"}:
            words.append(cleaned)
        if len(words) >= 5:
            break
    return words
