from __future__ import annotations

import base64
import mimetypes
import os
from io import BytesIO

import google.generativeai as genai
import httpx
from bs4 import BeautifulSoup
from docx import Document
from pypdf import PdfReader


TEXT_EXTENSIONS = {".md", ".markdown", ".txt", ".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".css", ".html", ".yml", ".yaml"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def extract_document_text(filename: str, data: bytes) -> str:
    ext = os.path.splitext(filename.lower())[1]
    if ext in {".md", ".markdown", ".txt"}:
        return data.decode("utf-8", errors="ignore")
    if ext == ".pdf":
        reader = PdfReader(BytesIO(data))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if ext == ".docx":
        doc = Document(BytesIO(data))
        paragraphs = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
        table_rows: list[str] = []
        for table in doc.tables:
            for row in table.rows:
                table_rows.append(" | ".join(cell.text.strip() for cell in row.cells))
        return "\n".join(paragraphs + table_rows).strip()
    raise ValueError(f"Unsupported document type: {ext or 'unknown'}")


async def extract_website_text(url: str) -> tuple[str, str]:
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        response = await client.get(url, headers={"User-Agent": "CodeAtlas/1.0"})
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "header"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())
    return title, text[:120_000]


def extract_image_text(filename: str, data: bytes) -> str:
    api_key = os.getenv("LLM_API_KEY") or os.getenv("EMBEDDING_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini OCR requires LLM_API_KEY or EMBEDDING_API_KEY in .env")

    genai.configure(api_key=api_key)
    mime_type = mimetypes.guess_type(filename)[0] or "image/png"
    model_name = os.getenv("LLM_MODEL", "gemini/gemini-2.5-flash").replace("gemini/", "")
    model = genai.GenerativeModel(model_name)
    image_payload = {
        "mime_type": mime_type,
        "data": base64.b64encode(data).decode("ascii"),
    }
    response = model.generate_content(
        [
            "Extract all useful text from this project screenshot or image. Preserve labels, errors, filenames, code, and UI copy.",
            image_payload,
        ]
    )
    text = getattr(response, "text", "").strip()
    if not text:
        raise RuntimeError("Gemini OCR returned no text")
    return text
