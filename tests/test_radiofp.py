import math
import unittest
from fractions import Fraction

from radiofp_lab import (
    ACC, BIAS, accuracy_at_separation, bias_in_lsb, bias_power_db,
    bias_power_ratio, chance, collapse_fraction, dc_estimate_std,
    error_rate, frames_to_halve_std, headroom_closed, headroom_loss_db,
    identity_bits, impersonation_bias, lift_over_chance,
    max_pairwise_distance, mean_pairwise_distance_disk, mixed_accuracy,
    never_mention_share_of_all, never_mention_share_of_collapsed,
    pairwise_separation_sigma, q_function, removal_dimension_loss,
    samples_in_frame, survivors, wilson_interval,
)


class TestHeadline(unittest.TestCase):
    def test_acc(self):
        self.assertEqual(ACC, Fraction(1983, 2000))
        self.assertEqual(error_rate(), Fraction(17, 2000))

    def test_chance(self):
        self.assertEqual(chance(12), Fraction(1, 12))
        self.assertAlmostEqual(float(chance(12)), 0.08333, places=4)

    def test_lift(self):
        self.assertEqual(lift_over_chance(), Fraction(1983, 2000) * 12)
        self.assertAlmostEqual(float(lift_over_chance()), 11.898, places=3)

    def test_headroom(self):
        self.assertAlmostEqual(float(headroom_closed()), 0.99073, places=4)

    def test_bits(self):
        self.assertAlmostEqual(identity_bits(12), 3.585, places=3)
        self.assertAlmostEqual(identity_bits(2), 1.0)


class TestBias(unittest.TestCase):
    def test_power_ratio(self):
        self.assertEqual(bias_power_ratio(), Fraction(121, 1000000))

    def test_power_db(self):
        self.assertAlmostEqual(bias_power_db(), -39.17, places=2)

    def test_headroom_loss_tiny(self):
        self.assertAlmostEqual(headroom_loss_db(), -0.096, places=3)
        self.assertGreater(headroom_loss_db(), -0.1)

    def test_lsb(self):
        self.assertEqual(bias_in_lsb(12), Fraction(11, 1000) * 4096)
        self.assertAlmostEqual(float(bias_in_lsb(12)), 45.056, places=3)
        self.assertAlmostEqual(float(bias_in_lsb(16)), 720.896, places=3)
        self.assertAlmostEqual(float(bias_in_lsb(8)), 2.816, places=3)


class TestFrame(unittest.TestCase):
    def test_samples(self):
        self.assertEqual(samples_in_frame(1_000_000), Fraction(2800))
        self.assertEqual(samples_in_frame(20_000_000), Fraction(56000))

    def test_dc_std(self):
        self.assertAlmostEqual(dc_estimate_std(1.0, 2800), 0.0189, places=4)
        self.assertAlmostEqual(dc_estimate_std(1.0, 56000), 0.004225, places=5)

    def test_halve(self):
        self.assertEqual(frames_to_halve_std(), 4)
        self.assertAlmostEqual(dc_estimate_std(2.0, 400),
                               dc_estimate_std(2.0, 100) / 2)


class TestClassifiers(unittest.TestCase):
    def test_collapse(self):
        self.assertEqual(collapse_fraction(), Fraction(8, 9))
        self.assertEqual(survivors(), 2)

    def test_never_mention(self):
        self.assertEqual(never_mention_share_of_collapsed(), Fraction(11, 16))
        self.assertEqual(never_mention_share_of_all(), Fraction(11, 18))

    def test_wilson(self):
        lo, hi = wilson_interval(16, 18)
        self.assertAlmostEqual(lo, 0.672, places=3)
        self.assertAlmostEqual(hi, 0.969, places=3)
        self.assertLess(lo, 16 / 18)
        self.assertGreater(hi, 16 / 18)


class TestGeometry(unittest.TestCase):
    def test_impersonation(self):
        own = (Fraction(3, 1000), Fraction(-2, 1000))
        tgt = (Fraction(-5, 1000), Fraction(4, 1000))
        self.assertEqual(impersonation_bias(own, tgt),
                         (Fraction(-8, 1000), Fraction(6, 1000)))

    def test_distances(self):
        self.assertEqual(max_pairwise_distance(BIAS), Fraction(22, 1000))
        self.assertAlmostEqual(mean_pairwise_distance_disk(1.0),
                               128 / (45 * math.pi), places=12)
        self.assertAlmostEqual(mean_pairwise_distance_disk(0.011),
                               0.00996, places=4)

    def test_separation_implied(self):
        d = pairwise_separation_sigma()
        self.assertGreater(d, 5.0)
        self.assertLess(d, 6.5)
        self.assertAlmostEqual(accuracy_at_separation(d), 0.9915, places=6)

    def test_separation_monotone(self):
        accs = [accuracy_at_separation(d) for d in (2, 3, 4, 5, 6)]
        self.assertEqual(accs, sorted(accs))
        self.assertLess(accs[0], 0.5)
        self.assertAlmostEqual(accs[-1], 0.9852, places=4)
        self.assertLess(accs[-1], 0.9915)  # implied separation is > 6 sigma

    def test_q(self):
        self.assertAlmostEqual(q_function(0), 0.5)
        self.assertAlmostEqual(q_function(1.959964), 0.025, places=5)


class TestRemovalAndMixing(unittest.TestCase):
    def test_dimension_loss(self):
        self.assertEqual(removal_dimension_loss(2800), Fraction(1, 2800))
        self.assertLess(float(removal_dimension_loss(2800)), 0.0004)

    def test_mixed(self):
        self.assertEqual(mixed_accuracy(Fraction(1)), Fraction(0))
        self.assertEqual(mixed_accuracy(Fraction(0)), Fraction(1, 2))
        self.assertEqual(mixed_accuracy(Fraction(4, 5)), Fraction(1, 10))


if __name__ == "__main__":
    unittest.main()
