# projectC

Integrates two **published module APIs** without copying or vendoring either
downstream implementation:

- **project A** — `company_shared_api.normalize_customer_id` (customer-ID normalization)
- **project B** — `order_api_b.validate_order` (B1 order validation)

projectC is a small experiment on **GitHub**. It consumes the A/B wheels from
the vendored wheelhouse (`vendor/wheels/`) and calls their public APIs only —
no A/B source is copied into this repository.

## Layout

```
projectC/
├── .github/
│   └── workflows/ci.yml    # GitHub Actions: pytest on push / PR
├── pyproject.toml           # metadata + pinned dependencies + CLI entry
├── README.md
├── docs/
│   └── api.md               # public consumer contract
├── src/project_c/
│   ├── __init__.py
│   ├── core.py              # integration layer (calls A + B public APIs)
│   └── cli.py               # console entry point (project-c-demo)
├── main.py                  # thin local-run fallback
├── tests/test_integration.py
└── vendor/
    ├── wheels/              # A/B wheels (offline install source)
    └── checksums.txt        # SHA-256 of the vendored wheels
```

## Dependencies (pinned)

| Coordinate | Provides | Source |
|---|---|---|
| `company-shared-api==0.1.0` | `normalize_customer_id` | `vendor/wheels` |
| `order-api-b==0.1.0` | `validate_order` (B1) | `vendor/wheels` |

The A/B wheels are not on public PyPI, so they are vendored under
`vendor/wheels/` and verified against `vendor/checksums.txt`.

## Public API (summary)

See `docs/api.md` for the full contract.

```python
from project_c import normalize_customer_id, validate_order, process_customer_and_order

normalize_customer_id("  cn- 001-a ")   # -> "CN001A"
validate_order({...})                    # B1 validation
process_customer_and_order("cn-1", {...})  # -> "CN1"
```

## Install & run

### Local demo

```bash
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
# 1) install the vendored A/B wheels
.\.venv\Scripts\python -m pip install --no-index --no-deps `
  --find-links vendor\wheels company-shared-api==0.1.0 order-api-b==0.1.0
# 2) install projectC + pytest
.\.venv\Scripts\python -m pip install -e ".[test]" --no-deps

# 3) run the demo
.\.venv\Scripts\python -m project_c.cli "  cn- 001-a "
# or via the installed console script:
.\.venv\Scripts\project-c-demo "  cn- 001-a "

# 4) run integration tests (expect 10 passed)
.\.venv\Scripts\python -m pytest
```

## GitHub workflow

- **Develop** on a feature branch, open a **pull request** to `main`.
- **GitHub Actions** runs the pytest job on every push/PR as the merge gate
  (installs the vendored A/B wheels + projectC, then runs `pytest`).
- This is a minimal experiment: there is no package publishing step and no
  internal registry; `vendor/wheels/` is the dependency source.

## Contract & change policy

- Input constraints, exception types, dependency versions, or pipeline
  semantics are contract changes and require a version bump plus a
  `docs/api.md` update.