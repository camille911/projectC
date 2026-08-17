"""Kept as a thin local-run fallback; the packaged entry point lives in
``project_c.cli`` (installed as the ``project-c-demo`` console script)."""
import sys

from project_c.cli import main

if __name__ == "__main__":
    raise SystemExit(main())