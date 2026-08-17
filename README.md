# projectC

Integrates two **published module APIs** without copying or vendoring either
downstream implementation:

- **project A** — `company_shared_api.normalize_customer_id` (customer-ID normalization)
- **project B** — `order_api_b.validate_order` (B1 order validation)

projectC is structured as a **deliverable package** (`project-c`): downstream
teams install it from the internal package registry and call its public API,
the same way projectC consumes A and B.

## Layout

```
projectC/
├── .gitlab-ci.yml           # CI: test -> build -> release
├── pyproject.toml           # metadata + pinned dependency coordinates + CLI entry
├── README.md
├── docs/
│   └── api.md               # public consumer contract for downstream teams
├── src/project_c/
│   ├── __init__.py
│   ├── core.py              # integration layer (calls A + B public APIs)
│   └── cli.py               # console entry point (project-c-demo)
├── tests/test_integration.py
└── vendor/
    ├── wheels/              # local-offline wheels (demo fallback)
    └── checksums.txt        # SHA-256 of the vendored wheels
```

## Dependencies (pinned)

| Coordinate | Provides | Source |
|---|---|---|
| `company-shared-api==0.1.0` | `normalize_customer_id` | internal registry |
| `order-api-b==0.1.0` | `validate_order` (B1) | internal registry |

Their wheels are pulled from the internal GitLab package registry in CI. The
`vendor/wheels/` folder is only an offline fallback for local demos; see
`vendor/checksums.txt` for integrity hashes.

## Public API (summary)

See `docs/api.md` for the full contract.

```python
from project_c import normalize_customer_id, validate_order, process_customer_and_order

normalize_customer_id("  cn- 001-a ")   # -> "CN001A"
validate_order({...})                    # B1 validation
process_customer_and_order("cn-1", {...})  # -> "CN1"
```

## Install & run

### As a consumer (internal registry)

```bash
pip install project-c==0.1.0
project-c-demo "  cn- 001-a "
```

### Local demo (no registry access)

```bash
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install --no-index --no-deps `
  --find-links vendor\wheels company-shared-api==0.1.0 order-api-b==0.1.0
.\.venv\Scripts\python -m pip install -e ".[test]"

$env:PYTHONPATH = "src"
.\.venv\Scripts\python main.py "  cn- 001-a "   # fallback entry
.\.venv\Scripts\python -m pytest                # 10 integration tests
```

## GitLab workflow

- **Develop** on a feature branch (`feature/...`), never directly on `main`.
- Merge via **MR + review**; CI enforces the test gate before merge.
- On a **tag** (`v0.1.0`), CI builds and publishes `project-c` to the internal
  package registry.
- Configure upstream indexes in `.gitlab-ci.yml` (`<PROJECT_A_ID>` /
  `<PROJECT_B_ID>`).

## Contract & change policy

- Input constraints, exception types, dependency versions, or pipeline
  semantics are contract changes and require a version bump plus a
  `docs/api.md` update.