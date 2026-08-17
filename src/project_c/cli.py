"""Command-line entry point for the projectC demo.

Calls the published module APIs (project A normalization + project B B1
validation) through the projectC integration layer.
"""
from __future__ import annotations

import json
import sys

from . import PipelineError, normalize_customer_id, process_customer_and_order, validate_order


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
        print("Usage: %s [<raw_customer_id>]" % sys.argv[0])
        return 0

    raw = argv[0] if argv else "  cn- 001-a "

    try:
        normalized = normalize_customer_id(raw)
        order = _sample_order(normalized)
        validate_order(order)
        result = process_customer_and_order(raw, order)
    except PipelineError as exc:
        print("[projectC] pipeline error: %s" % exc, file=sys.stderr)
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