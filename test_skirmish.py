import unittest

import numpy as np

from skirmish import match, slots


class SkirmishCalibrationTest(unittest.TestCase):
    def test_match_uses_client_pixels_and_ready_region(self):
        rng = np.random.default_rng(17)
        frame = rng.integers(0, 256, (200, 320), dtype=np.uint8)
        crop = frame[60:79, 80:105].copy()
        exact = match(frame, [crop], 0.95)
        self.assertIsNotNone(exact)
        self.assertEqual(exact[0], (92, 69))
        self.assertIsNone(match(frame, [crop], 0.95, (240, 100)))
        self.assertEqual(match(frame, [crop], 0.95, (95, 72))[0], (92, 69))

    def test_slots_respect_edges_and_sidebar(self):
        points = slots((500, 350), (1280, 720), 600, 72)
        self.assertGreaterEqual(len(points), 7)
        self.assertEqual(len(points), len(set(points)))
        self.assertTrue(all(16 <= x < 600 and 16 <= y < 704 for x, y in points))


if __name__ == '__main__':
    unittest.main()
