from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
load_dotenv(os.path.join(ROOT_DIR, ".env"))

os.environ.setdefault("EMBEDDING_DIMENSIONS", "768")
os.environ.setdefault("ENABLE_BACKEND_ACCESS_CONTROL", "false")


def normalize_payload(source_type: str, source: str, content: str, metadata: dict[str, Any] | None = None) -> str:
    metadata_lines = "\n".join(f"{key}: {value}" for key, value in (metadata or {}).items())
    return (
        f"Source-Type: {source_type}\n"
        f"Source: {source}\n"
        f"{metadata_lines}\n\n"
        f"{content.strip()}"
    ).strip()


async def remember_text(dataset: str, source_type: str, source: str, content: str, metadata: dict[str, Any] | None = None):
    import cognee

    payload = normalize_payload(source_type, source, content, metadata)
    return await cognee.remember(payload, dataset_name=dataset)


async def recall(dataset: str, question: str, session_id: str, top_k: int = 8):
    import cognee

    return await cognee.recall(
        query_text=question,
        datasets=[dataset],
        session_id=session_id,
        top_k=top_k,
        include_references=True,
    )


async def improve(dataset: str, build_global_context_index: bool = False):
    import cognee

    return await cognee.improve(
        dataset=dataset,
        build_global_context_index=build_global_context_index,
    )


async def forget(dataset: str, everything: bool = False, memory_only: bool = False):
    import cognee

    if everything:
        return await cognee.forget(everything=True, memory_only=memory_only)
    return await cognee.forget(dataset=dataset, memory_only=memory_only)


def serialize_cognee_result(item: Any) -> dict[str, Any]:
    if hasattr(item, "model_dump"):
        return item.model_dump(mode="json")
    if hasattr(item, "__dict__"):
        return dict(item.__dict__)
    return {"text": str(item)}


def result_text(item: Any) -> str:
    for attr in ("text", "answer", "content"):
        value = getattr(item, attr, None)
        if isinstance(value, str) and value.strip():
            return value.strip()
    data = serialize_cognee_result(item)
    for key in ("text", "answer", "content"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return str(item)
