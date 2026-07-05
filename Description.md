# Product Requirements Document (PRD)

# CodeAtlas

### AI-Powered Project Memory & Knowledge Intelligence Platform

**Version:** 1.0

---

## Overview

CodeAtlas is an AI-powered developer memory platform that continuously learns, organizes, and reasons over software projects. Instead of functioning as a traditional chatbot or RAG application, CodeAtlas acts as a persistent knowledge brain for an entire software project.

Every commit, documentation update, issue, pull request, meeting note, architecture document, PDF, image, transcript, and developer interaction becomes part of a continuously evolving knowledge graph.

Unlike conventional AI coding assistants that lose context after every conversation, CodeAtlas permanently remembers project knowledge, improves it over time, allows users to retrieve relationships between concepts, and supports removing obsolete knowledge when required.

The project is built around **Cognee**, which serves as the core memory engine. Cognee is not an optional integration—it is the foundation of the application.

---

## Primary Goal

Create an AI developer assistant that:

- Learns software projects over time.
- Builds persistent long-term memory.
- Organizes project knowledge into a knowledge graph.
- Allows intelligent retrieval beyond semantic search.
- Continuously improves stored knowledge.
- Allows obsolete information to be forgotten.
- Makes software architecture explainable.

---

## Core Problem

Modern AI coding assistants only understand the information placed inside the current prompt.

They do not remember:

- Previous architectural decisions
- Historical discussions
- Old implementations
- Design tradeoffs
- Documentation
- Issues
- Pull Requests
- Meeting notes
- Technical decisions

Developers repeatedly explain the same project context.

CodeAtlas solves this problem by giving software projects a persistent memory.

---

## About Cognee

CodeAtlas uses **Cognee** as its long-term memory engine.

**Official Documentation:** [https://docs.cognee.ai/](https://docs.cognee.ai/)

The AI builder should use the official Cognee documentation as the primary reference when implementing the memory layer and APIs.

---

## What is Cognee?

Cognee is an AI memory framework that transforms unstructured information into persistent structured knowledge.

Instead of storing raw embeddings alone, Cognee creates:

- Long-term memory
- Semantic memory
- Knowledge graphs
- Relationships between entities
- Searchable contextual memory
- Continually improving memories

Cognee provides lifecycle APIs that allow applications to continuously manage memory instead of simply storing vectors.

---

## Cognee Memory Lifecycle

The application should deeply integrate all major Cognee lifecycle APIs.

### `remember()`

Stores new information into memory.

Examples:

- GitHub repositories
- Documentation
- README files
- Pull Requests
- Issues
- PDFs
- Images (after OCR)
- Meeting notes
- Voice transcripts
- User notes

Every new piece of information entering the application should pass through `remember()`.

---

### `recall()`

Retrieves relevant knowledge using semantic search combined with graph reasoning.

Example questions:

- Why was MongoDB removed?
- Where is OAuth implemented?
- What APIs depend on authentication?
- Explain our deployment architecture.
- Which files discuss Redis caching?

---

### `improve()`

Continuously enriches memory.

Rather than storing isolated chunks, `improve()` should:

- Merge duplicate knowledge
- Create new entity relationships
- Improve graph quality
- Connect concepts
- Build richer project understanding
- Continuously evolve the knowledge graph

This lifecycle stage should happen automatically after new information is remembered.

---

### `forget()`

Allows users to remove knowledge.

Examples:

- Remove old architecture
- Forget deprecated libraries
- Remove deleted APIs
- Forget obsolete documentation

Future recalls should not include forgotten knowledge.

---

## Why Cognee is Critical

The application should not function like a standard Retrieval-Augmented Generation (RAG) chatbot.

Instead: **the memory itself becomes the product.**

Every major feature of CodeAtlas should interact with Cognee.

---

## Target Users

- Software Engineers
- Open Source Contributors
- Startup Teams
- Product Engineers
- Tech Leads
- Engineering Managers
- Students
- AI Developers

---

## Functional Requirements

### Repository Learning

Users can connect a GitHub repository.

The system should:

- Read repository metadata
- Read README
- Read documentation
- Read source code
- Read issues
- Read pull requests
- Read commit history

Store all information using Cognee.

---

### Documentation Learning

Users can upload:

- PDF
- Markdown
- TXT
- DOCX

The system should remember all uploaded content.

---

### Image Learning

Users can upload screenshots.

OCR extracts text.

The extracted text is remembered.

---

### Website Learning

Users provide URLs.

The application extracts page content.

The content becomes project memory.

---

### Knowledge Graph

Automatically build relationships between:

- APIs
- Classes
- Components
- Libraries
- Technologies
- Services
- Developers
- Architecture
- Features
- Issues

Display an interactive graph visualization.

---

### AI Chat

Users can ask project questions.

Examples:

- Why was PostgreSQL chosen?
- Explain authentication.
- Which APIs use Redis?
- What breaks if JWT is removed?
- Summarize deployment.
- List all payment integrations.

Responses should use Cognee recall instead of raw LLM prompting.

---

### Memory Timeline

Display chronological memory.

Example flow:

```
Repository Connected
        ↓
README Learned
        ↓
Issue Learned
        ↓
Architecture Improved
        ↓
Knowledge Graph Expanded
        ↓
Relationships Added
```

---

### Memory Inspector

Every memory should display:

- Source
- Type
- Created Time
- Last Updated
- Related Entities
- Connected Memories

Provide actions:

- Remember
- Improve
- Forget

---

### Knowledge Improvement

Background jobs should periodically call `improve()`.

Display:

- New relationships discovered
- Duplicate entities merged
- Knowledge quality improved

---

### Forget Center

Users can remove:

- Documents
- Libraries
- APIs
- Technologies
- Notes
- Repositories

Removed knowledge should no longer appear in recall.

---

## Data Sources

Support ingestion from:

- GitHub Repository
- README
- Markdown
- PDF
- DOCX
- TXT
- Images
- OCR
- Websites
- Manual Notes

Architecture should be modular so additional connectors can be added later.

---

## User Interface

### Dashboard

Display:

- Total Memories
- Knowledge Nodes
- Relationships
- Connected Repositories
- Uploaded Documents
- Memory Health
- Recent Activity

---

### Sidebar

- Dashboard
- Repositories
- Knowledge Graph
- Memory Timeline
- AI Chat
- Documents
- Memory Manager
- Settings

---

### Repository Page

- Repository overview
- Files indexed
- Issues learned
- Pull requests learned
- Commits processed
- Documentation status
- Knowledge summary

---

### Knowledge Graph

Interactive graph visualization.

Users can:

- Expand nodes
- Inspect relationships
- Navigate connected concepts
- Search nodes

---

### AI Chat

Persistent conversational interface.

Answers should always utilize Cognee recall.

---

### Timeline

Chronological visualization of memory creation and evolution.

---

### Memory Manager

Displays:

- All stored memories
- Memory metadata
- Related entities
- Delete actions
- Improve actions

---

## Non-Functional Requirements

- Fast semantic search
- Responsive UI
- Modular architecture
- Background ingestion
- Scalable connector system
- Clean separation between frontend, backend, AI layer, and memory layer
- Easy deployment
- Production-ready folder structure
- Type-safe APIs

---

## Technology Stack

### Frontend

- React.js
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- React Flow (Knowledge Graph)
- Framer Motion

---

### Backend

**FastAPI (Python)**

Responsibilities:

- API layer
- GitHub integration
- File ingestion
- OCR integration
- Website ingestion
- Cognee integration
- Background processing
- Gemini communication

---

### AI

**LLM:** Google Gemini 2.5 Flash

**Embeddings:** Gemini Embedding Model

---

### Memory Layer

**Cognee**

Responsibilities:

- `remember()`
- `recall()`
- `improve()`
- `forget()`
- Knowledge Graph
- Long-Term Memory
- Hybrid Retrieval

---

### Storage

Use Cognee's supported local storage configuration for graph, vector, and metadata during development. Keep the architecture storage-agnostic so production deployments can swap to supported backends without changing business logic.

---

## Software Architecture

```
                   React.js Frontend
                           │
                           │ REST API
                           ▼
                 FastAPI Backend (Python)
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
   GitHub API        Gemini API         OCR / Web Parser
        │                  │                  │
        └──────────────────┼──────────────────┘
                           ▼
                    Cognee Memory Layer
        ┌────────────────────────────────────┐
        │ remember()                         │
        │ recall()                           │
        │ improve()                          │
        │ forget()                           │
        │ Knowledge Graph                    │
        │ Semantic Memory                    │
        │ Long-Term Memory                   │
        └────────────────────────────────────┘
                           │
                           ▼
            Graph / Vector / Metadata Storage
```

---

## Project Folder Structure

```
codeatlas/

frontend/
    src/
    components/
    pages/
    hooks/
    services/
    assets/

backend/
    api/
    routes/
    services/
    cognee/
    github/
    ingestion/
    ocr/
    parsers/
    workers/
    models/

shared/

docs/
```

---

## Success Criteria

A successful implementation should demonstrate that CodeAtlas can:

- Learn software projects over time.
- Build persistent project memory.
- Organize knowledge into connected relationships.
- Retrieve contextual information beyond simple keyword search.
- Continuously improve project knowledge.
- Remove obsolete knowledge on demand.
- Provide developers with an explainable, searchable project intelligence system powered by Cognee.

Cognee should be the central capability of the application rather than an auxiliary feature. Every major workflow—from ingestion to retrieval and knowledge maintenance—should visibly exercise the memory lifecycle APIs (`remember`, `recall`, `improve`, and `forget`) to demonstrate the platform's long-term memory capabilities.