"""petrolytx-dca: Zero-dependency deterministic decline curve analysis."""

from .dca import (
    DAYS_PER_MONTH,
    aries_secant_to_nominal_monthly,
    arps_rate,
    calculate_eur,
    calculate_well_pv10,
    duong_rate,
    modified_hyperbolic_rate,
    nominal_monthly_to_aries_secant,
    switch_time,
)

__all__ = [
    "DAYS_PER_MONTH",
    "aries_secant_to_nominal_monthly",
    "nominal_monthly_to_aries_secant",
    "arps_rate",
    "switch_time",
    "modified_hyperbolic_rate",
    "calculate_eur",
    "duong_rate",
    "calculate_well_pv10",
]

__version__ = "0.1.0"
