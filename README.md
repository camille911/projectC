# projectC

Wire two *published* module APIs without copying their implementations:

- **project A** — `company_shared_api.normalize_customer_id` (customer-ID normalization)
- **project B** — `order_api_b.validate_order` (B1 order validation)

projectC never vendors or re-implements A or B. It imports and calls their
public module APIs directly, pinned to fixed wheel versions.

## Layout

```
projectC/
├── pyproject.toml          # metadata + pinned dependency coordinates
├── main.py                 # CLI demo
├── src/project_c/
│   ├── __init__.py
│   └── core.py             # composed pipeline
└── tests/test_integration.py
```

## Dependencies

Declared in `pyproject.toml` (version-pinned):

| Coordinate | Provides |
|---|---|
| `company-shared-api==0.1.0` | `normalize_customer_id`, `sign_request`, `mask_sensitive_fields` |
| `order-api-b==0.1.0` | `validate_order` (B1), `OrderValidationError` |

In a real deployment these wheels come from the company private PyPI index;
for this local demo the wheels are installed from a local wheelhouse.

## Install & run

**Real deployment** (wheels on the company private PyPI index):

```bash
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -e .[test]
```

**Local demo** (wheels vendored in `vendor/wheels`). Because
`order-api-b` still declares optional B3 deps (`b-contracts`,
`order-outbound-b3`) that are out of scope for the B1 baseline, install the
two vendored wheels with `--no-deps`:

```bash
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install --no-index --no-deps `
  --find-links vendor\wheels company-shared-api==0.1.0 order-api-b==0.1.0
.\.venv\Scripts\python -m pip install pytest
```

Then, from the project root, add `src` to the Python path and run:

```bash
$env:PYTHONPATH = "src"
.\.venv\Scripts\python main.py "  cn- 001-a "   # demo: A + B1
.\.venv\Scripts\python -m pytest                # integration tests (10)
```

## Contract

- `normalize_customer_id(value: str) -> str` (project A API)
- `validate_order(order: dict) -> None` (project B API, B1)
- `process_customer_and_order(customer_id, order) -> str`
