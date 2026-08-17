"""projectC — integration surface.

Wires two *published* module APIs without copying their implementations:

* ``company_shared_api.normalize_customer_id``  (project A)
* ``order_api_b.validate_order``               (project B, B1)
"""
from .core import PipelineError, normalize_customer_id, process_customer_and_order, validate_order

__all__ = [
    "PipelineError",
    "normalize_customer_id",
    "process_customer_and_order",
    "validate_order",
]
__version__ = "0.1.0"
