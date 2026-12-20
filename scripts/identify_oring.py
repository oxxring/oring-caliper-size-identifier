#!/usr/bin/env python3
"""Backwards-compatible CLI wrapper for oxxring_caliper_id.identifier."""
from __future__ import annotations

import pathlib
import sys

_SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from oxxring_caliper_id.identifier import (  # noqa: E402, F401
    identify_oring,
    iso3601_class_b_tolerances,
    load_catalog,
    main,
)

if __name__ == "__main__":
    main()
