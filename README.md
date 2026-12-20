# OXXRING Multi-Standard O-Ring Caliper Size Identifier (`oxxring-caliper-id`)

[![PyPI version](https://img.shields.io/pypi/v/oxxring-caliper-id.svg)](https://pypi.org/project/oxxring-caliper-id/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460958.svg)](https://doi.org/10.5281/zenodo.25460958)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Live Web Tool](https://img.shields.io/badge/Live%20Web%20Tool-oxxring.github.io-0f2942.svg)](https://oxxring.github.io/tools/caliper-identifier/)

Reverse-identify unknown O-rings directly from vernier caliper readings (`ID + CS` or `OD + CS`, in `mm` or `inches`) across **618 standard industrial sizes**:

- **SAE AS568D** (all 394 dash sizes `001`–`475`, with **BS 1806** equivalence tags)
- **ISO 3601 / DIN 3771 Metric** (103 common industrial sizes)
- **JIS B2401** (121 P, G, S, and V series sizes)

> **Use Online (Zero Install, 100% Client-Side):** [Launch Caliper Size Identifier →](https://oxxring.github.io/tools/caliper-identifier/) · [OXXRING Size Guide](https://oxxring.com/pages/size-guide) · [Groove DXF Generator](https://oxxring.github.io/tools/groove-dxf/) · [Elastomer MCP Server](https://pypi.org/project/oxxring-elastomer-mcp/)

## Key Engineering Features

- **Cross-Section Priority Weighting (2.5×)**: Because flexible elastomer IDs deflect under caliper jaws, the matcher weights cross-section (`CS`) accuracy 2.5× higher than `ID`.
- **Worn / Compressed Seal Recovery (`0–20%`)**: Optional compression-set compensation recovers the original nominal `CS` when measuring aged seals pulled from service.
- **ISO 3601-1 Class B Tolerance Verification**: Automatically checks whether measured `ΔID` and `ΔCS` fall within ISO 3601-1 Class B limits.
- **Both `ID + CS` and `OD + CS` Modes**: Measure outside diameter when small or rigid O-rings are difficult to span internally.
- **Zero Dependencies**: Pure Python 3 standard library (`>=3.9`), packaged with all 618 dimensional rows embedded.

## Quick Start (`pip` or `uvx`, Zero Dependencies)

```bash
# Install from PyPI
pip install oxxring-caliper-id

# Or run directly without installing via uvx
uvx oxxring-caliper-id --id 24.99 --cs 3.53

# Exact AS568-214 caliper measurement (mm)
oxxring-caliper-id --id 24.99 --cs 3.53 --json

# Worn O-ring with 2% cross-section flattening recovery
oxxring-caliper-id --id 25.15 --cs 3.46 --wear-pct 2

# Measure OD + CS in inches
oxxring-caliper-id --od 1.262 --cs 0.139 --inch

# Filter to JIS B2401 only
oxxring-caliper-id --id 24.70 --cs 3.50 --standards JIS
```

## Python Library Usage

```python
from oxxring_caliper_id import identify_oring

result = identify_oring(measured_id_mm=24.99, measured_cs_mm=3.53)
top = result["top_matches"][0]
print(top["designation"], top["bs1806_equivalent"], top["within_iso_class_b"])
# AS568-214 BS-214 True
```

## Run Verification Tests

```bash
python -B -m unittest discover -s tests -v
```

## Offline Browser App

Open [`web/index.html`](web/index.html) directly in any desktop or mobile browser—no network requests, no build step, zero external dependencies.
