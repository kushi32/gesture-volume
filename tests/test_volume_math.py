import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from volume_math import fingertip_distance, is_fist, pinch_to_volume, ratio_to_volume, smooth


class TestPinchToVolume(unittest.TestCase):
    def test_closed_pinch_is_zero(self):
        self.assertEqual(pinch_to_volume(0.02), 0.0)

    def test_fully_spread_is_100(self):
        self.assertEqual(pinch_to_volume(0.20), 100.0)

    def test_halfway_is_50(self):
        self.assertAlmostEqual(pinch_to_volume(0.11), 50.0)

    def test_clamped_below(self):
        self.assertEqual(pinch_to_volume(0.0), 0.0)

    def test_clamped_above(self):
        self.assertEqual(pinch_to_volume(0.50), 100.0)


class TestDistanceAndSmooth(unittest.TestCase):
    def test_distance_345_triangle(self):
        self.assertAlmostEqual(fingertip_distance((0, 0), (0.3, 0.4)), 0.5)

    def test_smooth_blends(self):
        self.assertAlmostEqual(smooth(0, 100, alpha=0.7), 70.0)


class TestRatioToVolume(unittest.TestCase):
    def test_closed_pinch_is_zero(self):
        self.assertEqual(ratio_to_volume(0.13), 0.0)  # measured closed ratio

    def test_comfortable_spread_is_100(self):
        self.assertEqual(ratio_to_volume(1.10), 100.0)

    def test_midpoint(self):
        self.assertAlmostEqual(ratio_to_volume(0.64), 50.0)


def make_hand(curled):
    """Fake 21 landmarks; curled = set of finger indexes (0=index..3=pinky)."""
    points = [(0.5, 0.9)] * 21  # wrist at bottom centre
    for i, (tip_i, pip_i) in enumerate([(8, 6), (12, 10), (16, 14), (20, 18)]):
        x = 0.35 + i * 0.1
        points[pip_i] = (x, 0.5)
        points[tip_i] = (x, 0.65) if i in curled else (x, 0.2)
    return points


class TestIsFist(unittest.TestCase):
    def test_all_curled_is_fist(self):
        self.assertTrue(is_fist(make_hand({0, 1, 2, 3})))

    def test_open_hand_is_not_fist(self):
        self.assertFalse(is_fist(make_hand(set())))

    def test_pointing_is_not_fist(self):
        self.assertFalse(is_fist(make_hand({1, 2, 3})))


if __name__ == "__main__":
    unittest.main()
