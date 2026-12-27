# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/). `ANTHROPIC_API_KEY` goes in a `.env` file in the repo root. On Windows, use Git Bash for the shell commands.

```bash
uv sync                                                   # install dependencies
./run.sh                                                  # start the app
cd backend && uv run uvicorn app:app --reload --port 8000  # same, manually
```

Web UI at `http://localhost:8000`, API docs at `/docs`.

```bash
uv run pytest                                             # run tests (from the repo root)
```

Tests live in `backend/tests/`. The API tests run against a mirror of `app.py`'s routes (`conftest.py`), not `app.py` itself, so route or model changes must be made in both.

Front-end checks use Prettier and need Node.js:

```bash
npm ci                                # install, once
./scripts/frontend-quality.sh         # check formatting and JS syntax
./scripts/frontend-quality.sh --fix   # format, then check
```

No build step is configured, and there is no Python formatter or linter.

The server must be started from `backend/`: imports are flat (`from config import config`), and `../docs`, `../frontend` and `./chroma_db` are resolved against the working directory.

## Architecture

A RAG chatbot over course transcripts: a FastAPI backend (`backend/`) that also serves a static, no-build frontend (`frontend/`, plain JS with `marked`). `RAGSystem` (`rag_system.py`) wires the components together; tunables and the Claude model ID are in `config.py`.

### Query flow

`POST /api/query` → `RAGSystem.query` → `AIGenerator.generate_response`. Retrieval is not done up front: Claude is offered tools and decides whether to search.

- Tools (`search_tools.py`) are `search_course_content` and `get_course_outline`. A new tool subclasses `Tool` and is registered in `RAGSystem.__init__`.
- There is **one tool round** per query: the follow-up API call is sent without `tools`. Multi-step tool use needs a change to `AIGenerator._handle_tool_execution`, plus the "one tool call per query" line in its system prompt.
- Sources shown in the UI travel outside the model response. Each tool sets `self.last_sources` (`{"text", "url"}` dicts), and `ToolManager` reads and then resets them after generation. This is shared mutable state on the tool instances.
- Conversation history is appended to the system prompt as text, not sent as message turns. It is held in memory by `SessionManager` (`MAX_HISTORY` counts exchanges) and lost on restart. The frontend calls `DELETE /api/sessions/{id}` when starting a new chat.

### Storage and ingestion

`vector_store.py` keeps two ChromaDB collections:

- `course_catalog`: one entry per course, **ID = course title**, with lessons stored as a JSON string in `lessons_json`.
- `course_content`: text chunks with `course_title`, `lesson_number` and `chunk_index` metadata.

A partial `course_name` is resolved by vector search on the catalog with no distance threshold, so any name matches some course once the catalog is non-empty.

On startup, every file in `docs/` is parsed, and courses whose title is already in the catalog are skipped. Editing a document or changing chunking logic therefore has no effect until you delete `backend/chroma_db/` (or call `add_course_folder(..., clear_existing=True)`).

`DocumentProcessor` expects this format (`.pdf` and `.docx` are accepted by extension but read as plain text):

```
Course Title: ...
Course Link: ...
Course Instructor: ...

Lesson 0: Title
Lesson Link: ...
<transcript>
```
