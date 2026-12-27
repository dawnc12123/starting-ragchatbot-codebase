#!/bin/bash
# Front-end quality checks.
#   ./scripts/frontend-quality.sh         check formatting and JS syntax
#   ./scripts/frontend-quality.sh --fix   reformat first, then check
set -euo pipefail

cd "$(dirname "$0")/.."

# Call Prettier through node: npm scripts run in cmd.exe on Windows, which
# cannot work from a UNC path such as \\wsl.localhost\...
prettier=node_modules/prettier/bin/prettier.cjs

if ! command -v node >/dev/null; then
    echo "Error: Node.js is not installed." >&2
    exit 1
fi

if [ ! -f "$prettier" ]; then
    echo "Error: Prettier is not installed. Run 'npm ci' first." >&2
    exit 1
fi

case "${1:-}" in
    --fix)
        echo "Formatting frontend/..."
        node "$prettier" --write frontend
        ;;
    "") ;;
    *)
        echo "Usage: $0 [--fix]" >&2
        exit 2
        ;;
esac

node "$prettier" --check frontend

echo "Checking JavaScript syntax..."
for file in frontend/*.js; do
    node --check "$file"
done

echo "All front-end checks passed."
