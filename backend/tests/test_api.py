"""Request/response tests for the HTTP API the frontend calls."""
import pytest


# --- POST /api/query ---------------------------------------------------------

def test_query_returns_answer_sources_and_new_session(
    client, mock_rag_system, sample_sources
):
    response = client.post("/api/query", json={"query": "What is MCP?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "MCP is a protocol.",
        "sources": sample_sources,
        "session_id": "session_1",
    }
    mock_rag_system.session_manager.create_session.assert_called_once_with()
    mock_rag_system.query.assert_called_once_with("What is MCP?", "session_1")


# The frontend sends session_id: null on the first message of a chat
@pytest.mark.parametrize("session_id", [None, ""])
def test_query_with_blank_session_id_creates_session(
    client, mock_rag_system, session_id
):
    response = client.post(
        "/api/query", json={"query": "Hi", "session_id": session_id}
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "session_1"
    mock_rag_system.session_manager.create_session.assert_called_once_with()


def test_query_reuses_existing_session(client, mock_rag_system):
    response = client.post(
        "/api/query", json={"query": "And lesson 2?", "session_id": "session_7"}
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "session_7"
    mock_rag_system.session_manager.create_session.assert_not_called()
    mock_rag_system.query.assert_called_once_with("And lesson 2?", "session_7")


def test_query_without_sources_returns_empty_list(client, mock_rag_system):
    mock_rag_system.query.return_value = ("General knowledge answer.", [])

    response = client.post("/api/query", json={"query": "What is 2+2?"})

    assert response.status_code == 200
    assert response.json()["sources"] == []


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"session_id": "session_1"},
        {"query": None},
        {"query": 42},
        {"query": "Hi", "session_id": 42},
    ],
)
def test_query_rejects_invalid_body(client, mock_rag_system, body):
    response = client.post("/api/query", json=body)

    assert response.status_code == 422
    mock_rag_system.query.assert_not_called()


def test_query_rejects_malformed_json(client, mock_rag_system):
    response = client.post(
        "/api/query",
        content="{not json",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    mock_rag_system.query.assert_not_called()


def test_query_failure_returns_500_with_detail(client, mock_rag_system):
    mock_rag_system.query.side_effect = RuntimeError("API key missing")

    response = client.post("/api/query", json={"query": "What is MCP?"})

    assert response.status_code == 500
    assert response.json() == {"detail": "API key missing"}


# --- GET /api/courses --------------------------------------------------------

def test_courses_returns_stats(client, sample_analytics):
    response = client.get("/api/courses")

    assert response.status_code == 200
    assert response.json() == sample_analytics


def test_courses_with_empty_catalog(client, mock_rag_system):
    empty = {"total_courses": 0, "course_titles": []}
    mock_rag_system.get_course_analytics.return_value = empty

    response = client.get("/api/courses")

    assert response.status_code == 200
    assert response.json() == empty


def test_courses_failure_returns_500_with_detail(client, mock_rag_system):
    mock_rag_system.get_course_analytics.side_effect = RuntimeError("db offline")

    response = client.get("/api/courses")

    assert response.status_code == 500
    assert response.json() == {"detail": "db offline"}


# --- DELETE /api/sessions/{session_id} ---------------------------------------

def test_delete_session(client, mock_rag_system):
    response = client.delete("/api/sessions/session_1")

    assert response.status_code == 204
    assert response.content == b""
    mock_rag_system.session_manager.delete_session.assert_called_once_with(
        "session_1"
    )


# --- GET / -------------------------------------------------------------------

def test_root_serves_index_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Test Frontend" in response.text


def test_unknown_path_returns_404(client):
    assert client.get("/no-such-file.js").status_code == 404
