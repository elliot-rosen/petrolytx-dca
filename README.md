# petrolytx-dca

Zero-dependency MIT-licensed Python routines for Arps (exponential, hyperbolic, harmonic, modified hyperbolic), Duong (2011) shale decline, exact SPEE/ARIES secant-effective conversions, and single-well monthly PV10 cash flow, maintained by [Petrolytx](https://petrolytx.com).

- **Try it in your browser (no login):** https://petrolytx.com/tools/decline-curve-calculator
- **Connect Claude or ChatGPT via MCP:** https://petrolytx.com/lp/ai-petroleum-engineering#connect-ai
- **Full web platform (Free 10 wells, Solo $49/mo):** https://petrolytx.com/pricing

## Included Routines

- `aries_secant_to_nominal_monthly(di_annual, b)`: exact SPEE secant-effective-to-nominal monthly conversion (`arps_rate(qi, di, b, 12.0) == qi * (1.0 - de_annual)`)
- `nominal_monthly_to_aries_secant(di_monthly, b)`: exact inverse conversion to annual secant effective decline
- `arps_rate(qi, di, b, t)` and `modified_hyperbolic_rate(qi, di, b, d_min, t)` (`d_min <= 0` means no terminal decline: the rate stays hyperbolic)
- `switch_time(di, b, d_min)`: month when hyperbolic instantaneous decline reaches terminal `d_min` (`math.inf` when `d_min <= 0`)
- `calculate_eur(qi, di, b, q_min, max_months, d_min)`: discrete monthly EUR and producing life to economic limit
- `duong_rate(q1, a, m, t)`: Duong (2011) unconventional shale decline rate
- `calculate_well_pv10(...)`: single-well monthly cash flow, EUR, PV10 net of CAPEX, and payout months

## Install

```bash
pip install git+https://github.com/elliot-rosen/petrolytx-dca.git
```

Python 3.9+ with zero third-party dependencies.

## Quick Start

```python
from petrolytx_dca import (
    aries_secant_to_nominal_monthly,
    arps_rate,
    calculate_eur,
    calculate_well_pv10,
)

# Convert 80% annual secant effective decline (b=0.8) to nominal monthly di
di = aries_secant_to_nominal_monthly(0.80, b=0.8)
assert abs(arps_rate(1000.0, di, 0.8, 12.0) - 200.0) < 1e-6

eur_bbl, months = calculate_eur(
    qi=1000.0, di=di, b=0.8, q_min=10.0, max_months=360, d_min=0.06 / 12.0
)
econ = calculate_well_pv10(qi=1000.0, di=di, b=0.8, oil_price=70.0, capex=6_500_000.0)
print(f"EUR: {eur_bbl / 1000:.1f} MBO | PV10: ${(econ['npv_usd'] or 0) / 1e6:.2f}MM")
```

## Reproducible 5-Well US Shale Benchmark

Run locally:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 benchmark.py
```

Reference output ($70/bbl oil, 75% NRI, 4.6% severance tax, $6,500/mo fixed OPEX, $6/bbl variable OPEX, 6%/yr terminal decline):

```text
Play                               qi (BOPD) De (%/yr)     b  EUR (MBO)  PV10 ($MM)  Payout (mo)
------------------------------------------------------------------------------------------------
Permian Midland - Wolfcamp A             950     68.0%  1.05      714.4       12.91          7.7
Permian Delaware - Bone Spring          1100     74.0%  1.10      688.4       11.35          9.1
Eagle Ford - Karnes Oil                  830     70.0%  1.05      582.2       10.02          8.4
Bakken - McKenzie County                 780     65.0%  0.95      602.1       10.42          9.0
SCOOP/STACK - Meramec                    720     62.0%  1.00      634.8       11.50          8.1
```

## License

MIT License. Copyright (c) 2026 Petrolytx.
