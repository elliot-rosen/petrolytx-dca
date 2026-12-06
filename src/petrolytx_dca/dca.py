"""Deterministic Arps, Modified Hyperbolic, Duong, ARIES conversions, and PV10 routines.

MIT License - Maintained by Petrolytx (https://petrolytx.com)
"""

from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

DAYS_PER_MONTH = 30.4375


def aries_secant_to_nominal_monthly(di_annual: float, b: float = 0.0) -> float:
    """Convert ARIES annual secant effective decline (fraction or percent) to nominal monthly decline.

    Follows the SPEE secant-effective definition so that:
        arps_rate(qi, di_monthly, b, 12.0) == qi * (1.0 - de_annual)
    """
    de = di_annual / 100.0 if di_annual > 1.0 else di_annual
    if de <= 0.0:
        return 0.0
    de = min(de, 0.9999)
    if abs(b) < 1e-4:
        return -math.log(1.0 - de) / 12.0
    return (math.pow(1.0 - de, -b) - 1.0) / (12.0 * b)


def nominal_monthly_to_aries_secant(di_monthly: float, b: float = 0.0) -> float:
    """Convert nominal monthly decline to annual secant effective decline fraction (0..1)."""
    if di_monthly <= 0.0:
        return 0.0
    if abs(b) < 1e-4:
        return 1.0 - math.exp(-12.0 * di_monthly)
    return 1.0 - math.pow(1.0 + 12.0 * b * di_monthly, -1.0 / b)


def arps_rate(qi: float, di: float, b: float, t: float) -> float:
    """Production rate at time t (months) for initial rate qi and nominal monthly decline di."""
    if t < 0.0 or di <= 0.0:
        return qi
    if abs(b) < 1e-4:
        return qi * math.exp(-di * t)
    if abs(b - 1.0) < 1e-4:
        return qi / (1.0 + di * t)
    denom = 1.0 + b * di * t
    return 0.0 if denom <= 0.0 else qi / math.pow(denom, 1.0 / b)


def switch_time(di: float, b: float, d_min: float) -> float:
    """Month when instantaneous hyperbolic decline reaches terminal exponential decline d_min.

    Returns math.inf when d_min <= 0 (no terminal decline: the curve never switches).
    """
    if d_min <= 0.0:
        return math.inf
    if b <= 0.0 or di <= d_min:
        return 0.0
    return (di / d_min - 1.0) / (b * di)


def modified_hyperbolic_rate(
    qi: float, di: float, b: float, d_min: float, t: float
) -> float:
    """Modified hyperbolic rate switching to terminal exponential decline d_min (monthly nominal).

    d_min <= 0 means no terminal decline, so the rate stays on the plain Arps hyperbolic curve.
    """
    if d_min <= 0.0:
        return arps_rate(qi, di, b, t)
    if b <= 0.0 or di <= d_min:
        return arps_rate(qi, di, 0.0, t)
    t_sw = switch_time(di, b, d_min)
    if t <= t_sw:
        return arps_rate(qi, di, b, t)
    q_sw = arps_rate(qi, di, b, t_sw)
    return q_sw * math.exp(-d_min * (t - t_sw))


def calculate_eur(
    qi: float,
    di: float,
    b: float,
    q_min: float = 10.0,
    max_months: int = 360,
    d_min: Optional[float] = 0.005,
) -> Tuple[float, int]:
    """Discrete monthly EUR (bbl or Mcf) and producing months to economic limit q_min."""
    total = 0.0
    for m in range(max_months):
        rate = (
            modified_hyperbolic_rate(qi, di, b, d_min, float(m))
            if (d_min and d_min > 0.0 and b > 0.0)
            else arps_rate(qi, di, b, float(m))
        )
        if rate < q_min:
            return total, m
        total += rate * DAYS_PER_MONTH
    return total, max_months


def duong_rate(q1: float, a: float, m: float, t: float) -> float:
    """Duong (2011) unconventional shale rate at time t >= 1 month."""
    t_eff = max(1.0, t)
    if a <= 0.0:
        return q1 * math.pow(t_eff, -m)
    if abs(m - 1.0) < 1e-4:
        return q1 * math.pow(t_eff, a - 1.0)
    exponent = (a / (1.0 - m)) * (math.pow(t_eff, 1.0 - m) - 1.0)
    return q1 * math.pow(t_eff, -m) * math.exp(exponent)


def calculate_well_pv10(
    qi: float,
    di: float,
    b: float,
    oil_price: float = 70.0,
    nri: float = 0.75,
    wi: float = 1.0,
    severance_tax_rate: float = 0.046,
    fixed_opex_monthly: float = 6500.0,
    var_opex_per_bbl: float = 6.0,
    capex: float = 6_500_000.0,
    discount_rate_annual: float = 0.10,
    d_min: Optional[float] = 0.005,
    max_months: int = 360,
) -> Dict[str, Optional[float]]:
    """Single-well monthly cash-flow summary returning EUR, PV10 (net of CAPEX), and payout months."""
    monthly_disc = math.pow(1.0 + discount_rate_annual, 1.0 / 12.0) - 1.0
    eur = 0.0
    npv = -capex * wi
    cum_cf = -capex * wi
    payout_month: Optional[float] = None
    producing_months = 0

    for month in range(max_months):
        rate = (
            modified_hyperbolic_rate(qi, di, b, d_min, float(month))
            if (d_min and d_min > 0.0 and b > 0.0)
            else arps_rate(qi, di, b, float(month))
        )
        gross_vol = rate * DAYS_PER_MONTH
        net_rev = gross_vol * nri * oil_price * (1.0 - severance_tax_rate)
        opex = (fixed_opex_monthly + gross_vol * var_opex_per_bbl) * wi
        cf = net_rev - opex
        if cf < 0.0:
            break
        eur += gross_vol
        producing_months += 1
        npv += cf / math.pow(1.0 + monthly_disc, month + 0.5)
        prev_cf = cum_cf
        cum_cf += cf
        if payout_month is None and cum_cf >= 0.0 and cf > 0.0:
            frac = -prev_cf / cf
            payout_month = float(month) + frac

    return {
        "eur_bbl": eur,
        "producing_months": float(producing_months),
        "npv_usd": npv,
        "payout_months": payout_month,
    }
