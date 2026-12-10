# shellcheck shell=bash
# Shared helpers for the notebook cleanup scripts.

nb_usage() {
  cat <<'USAGE'
Usage: nb-clean [--dry-run] PATH...

Strip saved outputs and execution counts from Jupyter notebooks.
PATH may be a notebook file or a directory searched recursively.

Options:
  -n, --dry-run  report notebooks that would change
  -h, --help     show this help
USAGE
}

nb_require_python() {
  if ! command -v python3 >/dev/null 2>&1; then
    echo 'python3 is required' >&2
    return 1
  fi
}
