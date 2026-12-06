import math
import unittest

from petrolytx_dca import (
    aries_secant_to_nominal_monthly,
    arps_rate,
    calculate_eur,
    calculate_well_pv10,
    duong_rate,
    modified_hyperbolic_rate,
    nominal_monthly_to_aries_secant,
    switch_time,
)


class TestPetrolytxDca(unittest.TestCase):
    def test_aries_round_trip_across_b_factors(self) -> None:
        for b in (0.0, 0.5, 0.8, 1.0, 1.2):
            for annual_pct in (10.0, 50.0, 80.0):
                di = aries_secant_to_nominal_monthly(annual_pct, b)
                q12 = arps_rate(1000.0, di, b, 12.0)
                self.assertAlmostEqual(q12, 1000.0 * (1.0 - annual_pct / 100.0), places=5)
                de_back = nominal_monthly_to_aries_secant(di, b)
                self.assertAlmostEqual(de_back, annual_pct / 100.0, places=6)

    def test_modified_hyperbolic_without_terminal_decline_is_pure_hyperbolic(self) -> None:
        # d_min = 0 means no terminal decline: the curve must stay hyperbolic, not turn exponential.
        q = modified_hyperbolic_rate(1000.0, 0.15, 1.2, 0.0, 24.0)
        self.assertAlmostEqual(q, arps_rate(1000.0, 0.15, 1.2, 24.0), places=9)
        self.assertAlmostEqual(q, 248.36, places=2)
        # A vanishing terminal decline converges to the same answer.
        self.assertAlmostEqual(modified_hyperbolic_rate(1000.0, 0.15, 1.2, 1e-12, 24.0), q, places=6)
        # Negative input is treated like no terminal decline, never as exponential decline.
        self.assertAlmostEqual(modified_hyperbolic_rate(1000.0, 0.15, 1.2, -0.01, 24.0), q, places=9)

    def test_switch_time_is_infinite_without_terminal_decline(self) -> None:
        self.assertEqual(switch_time(0.15, 1.2, 0.0), math.inf)
        self.assertEqual(switch_time(0.15, 1.2, -0.01), math.inf)

    def test_modified_hyperbolic_continuity_at_switch_time(self) -> None:
        di = aries_secant_to_nominal_monthly(70.0, 1.1)
        d_min = 0.06 / 12.0
        t_sw = switch_time(di, 1.1, d_min)
        self.assertGreater(t_sw, 0.0)
        q_before = modified_hyperbolic_rate(950.0, di, 1.1, d_min, t_sw - 1e-6)
        q_after = modified_hyperbolic_rate(950.0, di, 1.1, d_min, t_sw + 1e-6)
        self.assertAlmostEqual(q_before, q_after, places=3)

    def test_modified_hyperbolic_eur_is_bounded(self) -> None:
        di = aries_secant_to_nominal_monthly(70.0, 1.1)
        eur, months = calculate_eur(950.0, di, 1.1, q_min=10.0, max_months=360, d_min=0.06 / 12.0)
        self.assertGreater(eur / 1000.0, 350.0)
        self.assertLess(eur / 1000.0, 1200.0)
        self.assertLessEqual(months, 360)

    def test_duong_limit_case_m_equals_one(self) -> None:
        self.assertAlmostEqual(duong_rate(800.0, 1.0, 1.0, 12.0), 800.0, places=6)
        self.assertLess(duong_rate(800.0, 1.1, 1.2, 12.0), 800.0)

    def test_well_pv10_positive_at_base_deck(self) -> None:
        di = aries_secant_to_nominal_monthly(68.0, 1.05)
        econ = calculate_well_pv10(qi=950.0, di=di, b=1.05, oil_price=70.0, capex=6_500_000.0)
        self.assertIsNotNone(econ["payout_months"])
        assert econ["npv_usd"] is not None
        assert econ["payout_months"] is not None
        self.assertGreater(econ["npv_usd"], 0.0)
        self.assertGreater(econ["payout_months"], 6.0)
        self.assertLess(econ["payout_months"], 60.0)


if __name__ == "__main__":
    unittest.main()
