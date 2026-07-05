from __future__ import annotations

import base64
import os
import re
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from .parsers import TEXT_EXTENSIONS


MAX_FILE_BYTES = 80_000
MAX_FILES = 24


@dataclass(frozen=True)
class ParsedRepo:
    owner: str
    repo: str

    @property
    def dataset(self) -> str:
        return f"codeatlas:{self.owner}-{self.repo}".lower()

    @property
    def label(self) -> str:
        return f"{self.owner}/{self.repo}"


def parse_repo_url(value: str) -> ParsedRepo:
    value = value.strip()
    shorthand = re.match(r"^([\w.-]+)/([\w.-]+)$", value)
    if shorthand:
        return ParsedRepo(shorthand.group(1), shorthand.group(2).removesuffix(".git"))

    parsed = urlparse(value)
    if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
        raise ValueError("Only github.com public repositories are supported")
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) < 2:
        raise ValueError("GitHub URL must include owner and repository")
    return ParsedRepo(parts[0], parts[1].removesuffix(".git"))


async def fetch_public_repository(repo: ParsedRepo) -> tuple[str, dict]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "CodeAtlas/1.0"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async with httpx.AsyncClient(base_url="https://api.github.com", headers=headers, timeout=25) as client:
        metadata = await _json(client, f"/repos/{repo.owner}/{repo.repo}")
        readme = await _readme(client, repo)
        issues = await _json(client, f"/repos/{repo.owner}/{repo.repo}/issues?state=all&per_page=15")
        pulls = await _json(client, f"/repos/{repo.owner}/{repo.repo}/pulls?state=all&per_page=15")
        commits = await _json(client, f"/repos/{repo.owner}/{repo.repo}/commits?per_page=15")
        files, skipped = await _selected_files(client, repo, metadata.get("default_branch", "main"))

    sections = [
        f"# GitHub Repository: {repo.label}",
        f"Description: {metadata.get('description') or 'No description'}",
        f"Language: {metadata.get('language') or 'unknown'}",
        f"Stars: {metadata.get('stargazers_count', 0)}",
        f"Forks: {metadata.get('forks_count', 0)}",
        "\n## README\n" + (readme or "No README found."),
        "\n## Recent Issues\n" + _format_issues(issues),
        "\n## Recent Pull Requests\n" + _format_pulls(pulls),
        "\n## Recent Commits\n" + _format_commits(commits),
        "\n## Selected Files\n" + "\n\n".join(files),
    ]
    return "\n".join(sections), {
        "repo": repo.label,
        "files_indexed": len(files),
        "files_skipped": skipped,
        "issues": len(issues) if isinstance(issues, list) else 0,
        "pulls": len(pulls) if isinstance(pulls, list) else 0,
        "commits": len(commits) if isinstance(commits, list) else 0,
    }


async def _json(client: httpx.AsyncClient, path: str):
    response = await client.get(path)
    response.raise_for_status()
    return response.json()


async def _readme(client: httpx.AsyncClient, repo: ParsedRepo) -> str:
    try:
        data = await _json(client, f"/repos/{repo.owner}/{repo.repo}/readme")
        raw = base64.b64decode(data.get("content", "")).decode("utf-8", errors="ignore")
        return raw[:80_000]
    except httpx.HTTPError:
        return ""


async def _selected_files(client: httpx.AsyncClient, repo: ParsedRepo, branch: str) -> tuple[list[str], int]:
    tree = await _json(client, f"/repos/{repo.owner}/{repo.repo}/git/trees/{branch}?recursive=1")
    files: list[str] = []
    skipped = 0
    for item in tree.get("tree", []):
        if len(files) >= MAX_FILES:
            break
        path = item.get("path", "")
        size = item.get("size") or 0
        ext = os.path.splitext(path.lower())[1]
        if item.get("type") != "blob" or ext not in TEXT_EXTENSIONS or size > MAX_FILE_BYTES:
            skipped += 1
            continue
        if not _looks_useful(path):
            skipped += 1
            continue
        try:
            content_data = await _json(client, f"/repos/{repo.owner}/{repo.repo}/contents/{path}?ref={branch}")
            content = base64.b64decode(content_data.get("content", "")).decode("utf-8", errors="ignore")
            files.append(f"### {path}\n{content[:MAX_FILE_BYTES]}")
        except Exception:
            skipped += 1
    return files, skipped


def _looks_useful(path: str) -> bool:
    lowered = path.lower()
    blocked = ("node_modules/", "dist/", "build/", ".git/", "package-lock.json", "pnpm-lock.yaml")
    if any(part in lowered for part in blocked):
        return False
    preferred = ("readme", "docs/", "src/", "app/", "server/", "client/", "api/", "components/", "package.json", "pyproject.toml")
    return any(part in lowered for part in preferred)


def _format_issues(items) -> str:
    if not isinstance(items, list):
        return "No issues available."
    pure_issues = [item for item in items if "pull_request" not in item]
    return "\n".join(f"- #{item.get('number')} {item.get('title')} [{item.get('state')}]" for item in pure_issues[:10]) or "No issues available."


def _format_pulls(items) -> str:
    if not isinstance(items, list):
        return "No pull requests available."
    return "\n".join(f"- #{item.get('number')} {item.get('title')} [{item.get('state')}]" for item in items[:10]) or "No pull requests available."


def _format_commits(items) -> str:
    if not isinstance(items, list):
        return "No commits available."
    lines = []
    for item in items[:10]:
        commit = item.get("commit", {})
        author = commit.get("author", {})
        message = (commit.get("message") or "").splitlines()[0]
        lines.append(f"- {item.get('sha', '')[:7]} {message} by {author.get('name', 'unknown')}")
    return "\n".join(lines) or "No commits available."
