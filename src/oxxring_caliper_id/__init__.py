"""OXXRING Multi-Standard O-Ring Caliper Size Identifier (AS568 / BS 1806 / ISO 3601 / JIS B2401)."""

from .identifier import (
    identify_oring,
    iso3601_class_b_tolerances,
    load_catalog,
)

__version__ = "1.1.0"
__all__ = [
    "__version__",
    "identify_oring",
    "iso3601_class_b_tolerances",
    "load_catalog",
]
