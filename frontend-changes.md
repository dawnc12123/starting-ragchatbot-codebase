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
