from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


DatasetName = str
JobStatus = Literal["queued", "running", "completed", "failed"]
ActivityType = Literal[
    "remember",
    "recall",
    "improve",
    "forget",
    "repository",
    "document",
    "image",
    "website",
]


class NoteRequest(BaseModel):
    content: str = Field(min_length=1)
    title: str = "Manual note"
    dataset: DatasetName = "codeatlas:default"


class WebsiteRequest(BaseModel):
    url: HttpUrl
    dataset: DatasetName = "codeatlas:default"


class RepositoryRequest(BaseModel):
    url: str = Field(min_length=1)
    dataset: DatasetName | None = None


class RecallRequest(BaseModel):
    question: str = Field(min_length=1)
    dataset: DatasetName = "codeatlas:default"
    session_id: str = "codeatlas-chat"
    top_k: int = Field(default=8, ge=1, le=25)


class ImproveRequest(BaseModel):
    dataset: DatasetName = "codeatlas:default"
    build_global_context_index: bool = False


class ForgetRequest(BaseModel):
    dataset: DatasetName = "codeatlas:default"
    everything: bool = False
    memory_only: bool = False
    reason: str | None = None


class Job(BaseModel):
    id: str
    kind: str
    title: str
    dataset: DatasetName
    status: JobStatus = "queued"
    progress: int = Field(default=0, ge=0, le=100)
    detail: str = ""
    created_at: datetime
    updated_at: datetime
    result: dict[str, Any] | None = None
    error: str | None = None


class Activity(BaseModel):
    id: str
    type: ActivityType
    title: str
    detail: str
    dataset: DatasetName
    status: Literal["success", "running", "failed"] = "success"
    created_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphPreview(BaseModel):
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


class JobResponse(BaseModel):
    job_id: str
    status_url: str


class RecallResponse(BaseModel):
    answer: str
    raw_results: list[dict[str, Any]]
    dataset: DatasetName
