"""Integration core for projectC.

This module composes two *published* module APIs and intentionally imports
nothing more than their public functions:

* ``company_shared_api.normalize_customer_id``  -- project A, customer-ID normalization
* ``order_api_b.validate_order``                 -- project B, B1 order validation

No implementation of A or B is copied here; we only call their public APIs.
"""
from __future__ import annotations

from typing import Any

import company_shared_api
import order_api_b


class PipelineError(Exception):
    """Raised when the composed pipeline cannot complete."""


def normalize_customer_id(value: str) -> str:
    """Delegate to project A's public normalizer (URL/API semantics).

    Parameters
    ----------
    value : str
        Raw customer identifier.

    Returns
    -------
    str
        Normalized identifier via ``company_shared_api.normalize_customer_id``.
    """
    try:
        return company_shared_api.normalize_customer_id(value)
    except (TypeError, ValueError) as exc:
        raise PipelineError(f"customer normalization failed: {exc}") from exc


def validate_order(order: dict[str, Any]) -> None:
    """Delegate to project B's B1 order validation.

    Parameters
    ----------
    order : dict
        Order payload; must satisfy the order contract.

    Raises
    ------
    PipelineError
        If validation fails, wrapping B's ``OrderValidationError``.
    """
    try:
        order_api_b.validate_order(order)
    except order_api_b.OrderValidationError as exc:
        raise PipelineError(f"B1 order validation failed: {exc}") from exc


def process_customer_and_order(
    customer_id: str,
    order: dict[str, Any],
) -> str:
    """Compose A customer-ID normalization with B1 order validation.

    The order's ``customer_id`` is normalized *before* B1 validation so both
    downstream assets are exercised on a single, coherent payload.

    Parameters
    ----------
    customer_id : str
        Raw customer identifier to normalize via project A.
    order : dict
        Order dictionary validated by project B (B1).

    Returns
    -------
    str
        The normalized customer ID.

    Raises
    ------
    PipelineError
        On any downstream failure.
    """
    normalized = normalize_customer_id(customer_id)

    # Apply the normalized ID so the order B1 validation sees consistent data.
    effective_order = dict(order)
    effective_order["customer_id"] = normalized
    validate_order(effective_order)

    return normalized
