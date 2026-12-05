"""Reproducible 5-well US shale decline curve & PV10 benchmark (Petrolytx MIT benchmark)."""

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))

from petrolytx_dca import aries_secant_to_nominal_monthly, calculate_eur, calculate_well_pv10

WELLS = [
    ("Permian Midland - Wolfcamp A", 950.0, 68.0, 1.05, 10.0, 6_500_000.0),
    ("Permian Delaware - Bone Spring", 1100.0, 74.0, 1.10, 12.0, 7_500_000.0),
    ("Eagle Ford - Karnes Oil", 830.0, 70.0, 1.05, 10.0, 5_800_000.0),
    ("Bakken - McKenzie County", 780.0, 65.0, 0.95, 10.0, 6_200_000.0),
    ("SCOOP/STACK - Meramec", 720.0, 62.0, 1.00, 10.0, 5_500_000.0),
]

if __name__ == "__main__":
    header = (
        f"{'Play':<34} {'qi (BOPD)':>9} {'De (%/yr)':>9} {'b':>5} "
        f"{'EUR (MBO)':>10} {'PV10 ($MM)':>11} {'Payout (mo)':>12}"
    )
    print(header)
    print("-" * len(header))
    for name, qi, de, b, qmin, capex in WELLS:
        di = aries_secant_to_nominal_monthly(de, b)
        eur_bbl, _ = calculate_eur(qi, di, b, q_min=qmin, max_months=360, d_min=0.06 / 12.0)
        econ = calculate_well_pv10(qi=qi, di=di, b=b, oil_price=70.0, capex=capex)
        npv_mm = (econ["npv_usd"] or 0.0) / 1_000_000.0
        payout = f"{econ['payout_months']:.1f}" if econ["payout_months"] is not None else "N/A"
        print(
            f"{name:<34} {qi:>9.0f} {de:>8.1f}% {b:>5.2f} "
            f"{eur_bbl / 1000.0:>10.1f} {npv_mm:>11.2f} {payout:>12}"
        )
