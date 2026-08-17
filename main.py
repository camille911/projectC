"""projectC demo entry point.

Integrates project A customer-ID normalization with project B B1 order
validation by calling the published module APIs directly.
"""
import json
import sys

from project_c import PipelineError, normalize_customer_id, process_customer_and_order, validate_order


def _sample_order(customer_id: str) -> dict:
    return {
        "order_id": "ORD-1",
        "customer_id": customer_id,
        "amount": "12.34",
        "currency": "CNY",
    }


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        print("Usage: python main.py [<raw_customer_id>]")
        return 0

    raw = argv[0] if argv else "  cn- 001-a "

    try:
        normalized = normalize_customer_id(raw)
        order = _sample_order(normalized)
        validate_order(order)
        result = process_customer_and_order(raw, order)
    except PipelineError as exc:
        print(f"[projectC] pipeline error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps({
        "raw_customer_id": raw,
        "normalized_customer_id": result,
        "order": order,
        "b1_validated": True,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
