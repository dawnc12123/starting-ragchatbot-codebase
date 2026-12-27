# Changes: API testing infrastructure

No files in `frontend/` and no application code changed. This work adds tests
for the HTTP API that the frontend calls.

## Added

- `backend/tests/conftest.py`: shared fixtures (mock `RAGSystem`, sample sources
  and course stats, temporary static directory, `TestClient`) and
  `create_test_app()`.
- `backend/tests/test_api.py`: 18 test cases.
  - `POST /api/query`: new and existing sessions, sources, invalid input (422),
    backend errors (500).
  - `GET /api/courses`: populated catalog, empty catalog, backend errors (500).
  - `DELETE /api/sessions/{id}`: used by the frontend's New Chat button.
  - `GET /`: serves `index.html`; unknown paths return 404.

## Changed

- `pyproject.toml`: added `[tool.pytest.ini_options]` and a `dev` dependency
  group (`pytest`, `httpx`).
- `uv.lock`: updated for the new dependencies.
- `CLAUDE.md`: documented how to run the tests.

## Running

```bash
uv run pytest
```

## Limitations

- The tests run against a mirror of `backend/app.py`'s routes and models,
  because importing `app.py` builds a real `RAGSystem` and mounts `../frontend`.
  A change made only in `app.py` will not be caught: update `create_test_app()`
  along with it.
- `GET /` is tested against a placeholder `index.html`, not the real frontend.
- There were no earlier tests in the repository, so `RAGSystem`, the search
  tools and the other components still have no unit tests.
