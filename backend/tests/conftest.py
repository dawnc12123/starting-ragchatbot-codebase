"""Shared fixtures for the API tests.

backend/app.py cannot be imported in tests: at import time it builds a real
RAGSystem (ChromaDB, embedding model) and mounts ../frontend relative to the
working directory. The fixtures here build a separate test app that mirrors its
routes around a mock RAGSystem.

Because it is a mirror, a change to a route or model in app.py must be repeated
in create_test_app().
"""
from typing import List, Optional
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from pydantic import BaseModel


class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class Source(BaseModel):
    text: str
    url: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
    session_id: str


class CourseStats(BaseModel):
    total_courses: int
    course_titles: List[str]


def create_test_app(rag_system, static_dir) -> FastAPI:
    """Build an app with the same routes as backend/app.py."""
    app = FastAPI(title="Course Materials RAG System (test)")

    @app.post("/api/query", response_model=QueryResponse)
    async def query_documents(request: QueryRequest):
        try:
            session_id = request.session_id
            if not session_id:
                session_id = rag_system.session_manager.create_session()

            answer, sources = rag_system.query(request.query, session_id)

            return QueryResponse(
                answer=answer,
                sources=sources,
                session_id=session_id
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.delete("/api/sessions/{session_id}", status_code=204)
    async def delete_session(session_id: str):
        rag_system.session_manager.delete_session(session_id)

    @app.get("/api/courses", response_model=CourseStats)
    async def get_course_stats():
        try:
            analytics = rag_system.get_course_analytics()
            return CourseStats(
                total_courses=analytics["total_courses"],
                course_titles=analytics["course_titles"]
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Mounted last so it does not shadow the API routes
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

    return app


# --- Test data ---------------------------------------------------------------

@pytest.fixture
def sample_sources():
    """Sources in the shape the search tools produce: with and without a link."""
    return [
        {"text": "Intro to MCP - Lesson 1", "url": "https://example.com/mcp/1"},
        {"text": "Intro to MCP - Lesson 2", "url": None},
    ]


@pytest.fixture
def sample_analytics():
    return {
        "total_courses": 2,
        "course_titles": ["Intro to MCP", "Advanced Retrieval"],
    }


# --- Mocks and app -----------------------------------------------------------

@pytest.fixture
def mock_rag_system(sample_sources, sample_analytics):
    """Stand-in for RAGSystem: no vector store, embeddings or Anthropic calls."""
    rag = MagicMock()
    rag.query.return_value = ("MCP is a protocol.", sample_sources)
    rag.get_course_analytics.return_value = sample_analytics
    rag.session_manager.create_session.return_value = "session_1"
    return rag


@pytest.fixture
def static_dir(tmp_path):
    """Minimal frontend, so tests do not depend on the working directory."""
    (tmp_path / "index.html").write_text(
        "<!DOCTYPE html><title>Test Frontend</title>", encoding="utf-8"
    )
    return tmp_path


@pytest.fixture
def client(mock_rag_system, static_dir):
    app = create_test_app(mock_rag_system, static_dir)
    with TestClient(app) as test_client:
        yield test_client
