from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from .models import Activity, ActivityType, GraphPreview, Job


jobs: dict[str, Job] = {}
activities: list[Activity] = []
graph_nodes: dict[str, dict] = {}
graph_edges: dict[str, dict] = {}


def now() -> datetime:
    return datetime.now(timezone.utc)


def create_job(kind: str, title: str, dataset: str) -> Job:
    job = Job(
        id=str(uuid4()),
        kind=kind,
        title=title,
        dataset=dataset,
        created_at=now(),
        updated_at=now(),
    )
    jobs[job.id] = job
    add_activity(kind_to_activity(kind), title, "Queued for memory ingestion", dataset, "running")
    return job


def update_job(job_id: str, **changes) -> Job:
    job = jobs[job_id]
    for key, value in changes.items():
        setattr(job, key, value)
    job.updated_at = now()
    jobs[job_id] = job
    return job


def add_activity(
    activity_type: ActivityType,
    title: str,
    detail: str,
    dataset: str,
    status: str = "success",
    metadata: dict | None = None,
) -> Activity:
    activity = Activity(
        id=str(uuid4()),
        type=activity_type,
        title=title,
        detail=detail,
        dataset=dataset,
        status=status,  # type: ignore[arg-type]
        created_at=now(),
        metadata=metadata or {},
    )
    activities.insert(0, activity)
    del activities[100:]
    return activity


def add_graph_source(dataset: str, source_type: str, label: str, details: list[str] | None = None) -> None:
    dataset_id = f"dataset:{dataset}"
    source_id = f"{source_type}:{label}".lower()
    graph_nodes[dataset_id] = {
        "id": dataset_id,
        "type": "dataset",
        "data": {"label": dataset, "kind": "Dataset"},
        "position": {"x": 0, "y": 0},
    }
    graph_nodes[source_id] = {
        "id": source_id,
        "type": "source",
        "data": {"label": label[:42], "kind": source_type.title()},
        "position": {"x": 260 + (len(graph_nodes) % 4) * 130, "y": 80 + (len(graph_nodes) % 5) * 95},
    }
    edge_id = f"{dataset_id}->{source_id}"
    graph_edges[edge_id] = {
        "id": edge_id,
        "source": dataset_id,
        "target": source_id,
        "label": "remembers",
    }

    for index, detail in enumerate((details or [])[:5]):
        detail_id = f"{source_id}:detail:{index}:{detail[:24]}".lower()
        graph_nodes[detail_id] = {
            "id": detail_id,
            "type": "memory",
            "data": {"label": detail[:36], "kind": "Memory"},
            "position": {"x": 560 + index * 80, "y": 40 + index * 80},
        }
        graph_edges[f"{source_id}->{detail_id}"] = {
            "id": f"{source_id}->{detail_id}",
            "source": source_id,
            "target": detail_id,
            "label": "contains",
        }


def get_graph_preview() -> GraphPreview:
    return GraphPreview(nodes=list(graph_nodes.values()), edges=list(graph_edges.values()))


def kind_to_activity(kind: str) -> ActivityType:
    if kind in {"document", "image", "website", "repository"}:
        return kind  # type: ignore[return-value]
    return "remember"
