"""Integration tests for projectC.

These tests prove that projectC calls the *published* project A and project B
APIs (not reimplementations) by exercising known contract vectors.
"""
import pytest

from project_c import (
    PipelineError,
    normalize_customer_id,
    process_customer_and_order,
    validate_order,
)


class TestNormalizeCustomerId:
    """Vectors from project A's published contract."""

    def test_spaces_and_hyphens_upper(self):
        assert normalize_customer_id("  cn- 001-a ") == "CN001A"

    def test_unicode_kept(self):
        assert normalize_customer_id("客户-001") == "客户001"

    def test_non_string_raises(self):
        with pytest.raises(PipelineError):
            normalize_customer_id(12345)

    def test_empty_after_strip_raises(self):
        with pytest.raises(PipelineError):
            normalize_customer_id("  -  ")


class TestValidateOrder:
    """B1 validation vectors from project B's published contract."""

    def test_valid_order_passes(self):
        order = {
            "order_id": "ORD-1",
            "customer_id": "客户-001",
            "amount": "12.34",
            "currency": "CNY",
        }
        assert validate_order(order) is None

    def test_extra_fields_ignored(self):
        order = {
            "order_id": "ORD-1",
            "customer_id": "CN001A",
            "amount": "0.01",
            "currency": "HKD",
            "note": "ignored by B1",
        }
        assert validate_order(order) is None

    def test_bad_amount_raises(self):
        order = {
            "order_id": "ORD-1",
            "customer_id": "CN001A",
            "amount": "1",
            "currency": "CNY",
        }
        with pytest.raises(PipelineError):
            validate_order(order)

    def test_bad_currency_raises(self):
        order = {
            "order_id": "ORD-1",
            "customer_id": "CN001A",
            "amount": "1.00",
            "currency": "EUR",
        }
        with pytest.raises(PipelineError):
            validate_order(order)


class TestPipeline:
    """Composed A + B1 behavior."""

    def test_returns_normalized_id(self):
        order = {
            "order_id": "ORD-9",
            "customer_id": "unused",
            "amount": "10.25",
            "currency": "USD",
        }
        result = process_customer_and_order("  cn- 9 ", order)
        assert result == "CN9"

    def test_invalid_order_fails_pipeline(self):
        order = {
            "order_id": "",
            "customer_id": "CN9",
            "amount": "1.00",
            "currency": "CNY",
        }
        with pytest.raises(PipelineError):
            process_customer_and_order("cn-9", order)
