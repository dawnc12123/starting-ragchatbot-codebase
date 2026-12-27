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

# Front-end changes: code quality tooling

## Summary

Added automatic formatting and quality checks for `frontend/`, and formatted the
existing files. There are no intended changes to behaviour or appearance.

**Prettier is used instead of Black.** Black only formats Python and cannot
format HTML, CSS or JavaScript. The work was limited to the front end, so Black
was not installed and no Python files were touched.

## New files

| File | Purpose |
| --- | --- |
| `package.json`, `package-lock.json` | Pins Prettier 3.10.3; defines `npm run format` and `npm run format:check` |
| `.prettierrc.json` | 88-column lines (Black's default), 4-space indent, single quotes, any line ending accepted |
| `scripts/frontend-quality.sh` | Checks formatting and JavaScript syntax; `--fix` reformats first |

The tooling sits at the repo root because FastAPI serves everything in
`frontend/` to the browser.

## Modified files

- `frontend/index.html`, `frontend/script.js`, `frontend/style.css`: reformatted
  by Prettier. Most of the diff is in `index.html`, from indenting `<head>` and
  `<body>` and wrapping long tags.
- `.gitignore`: ignores `node_modules/`.
- `CLAUDE.md`: documents the new commands.

## Usage

Requires Node.js.

```bash
npm ci                                # install, once
./scripts/frontend-quality.sh         # check
./scripts/frontend-quality.sh --fix   # format, then check
```

On Windows, run these from Git Bash. `npm run` scripts do not work from a
`\\wsl.localhost\...` path, but the shell script does.

# Frontend Changes: Dark / Light Theme Toggle

## Behavior
- A round sun/moon button sits in the top-right corner. It shows a sun in the dark theme and a moon in the light theme.
- Dark remains the default. The choice is not saved, so a page reload returns to dark.

## `frontend/index.html`
- Added the `#themeToggle` button with two inline SVG icons, placed first in `<body>` so it is first in the tab order.
- Bumped the cache-busting versions of `style.css` (v15) and `script.js` (v13).

## `frontend/style.css`
- Added a `:root[data-theme="light"]` block that overrides the color variables.
- Moved hardcoded colors (source link arrow, code background, welcome shadow, error and success text) into variables so both themes can set them.
- Added `--message-shadow` so assistant bubbles stand out on the light background.
- Added toggle styles: hover and keyboard focus states, and a rotate/fade icon swap.
- Added the `.theme-transition` class for a 0.3s color transition during a switch. Animations are off under `prefers-reduced-motion`.
- Increased the top padding of `.chat-messages` so the button doesn't cover messages at the top.
- Fixed the blockquote border, which referenced an undefined `--primary` variable and so never showed.

## `frontend/script.js`
- Added `toggleTheme()`, which sets `data-theme` on `<html>`, applies the transition class temporarily, and updates the button's `aria-label` and tooltip.

## Accessibility
- Native `<button>`, so Tab, Enter and Space work.
- The label names the action ("Switch to light theme" / "Switch to dark theme"); icons are hidden from screen readers.
