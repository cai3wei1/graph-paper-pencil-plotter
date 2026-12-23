import unittest
import numpy as np
from graphpaper import ticks, expressions, layout


class BasicTests(unittest.TestCase):
    def test_expression(self):
        y = expressions.evaluate("2*x + sin(0)", np.array([1.0, 2.0]))
        self.assertTrue(np.allclose(y, [2.0, 4.0]))

    def test_expression_rejects_unsafe(self):
        with self.assertRaises(ValueError):
            expressions.evaluate("__import__('os')", 1)

    def test_integer_ticks(self):
        vals, step, dec = ticks.choose({"min": 0, "max": 180}, 18)
        self.assertEqual(dec, 0)
        self.assertTrue(all(float(v).is_integer() for v in vals))

    def test_layout_four(self):
        cfg = {"page": {"size": "A4", "orientation": "portrait",
                        "margin_mm": 10, "gap_mm": 8},
               "panels": [{"grid": {"width_cm": 8, "height_cm": 10},
                           "x": {"min": 0, "max": 80},
                           "y": {"min": 0, "max": 50}} for _ in range(4)]}
        page = layout.compute(cfg)
        self.assertEqual(len(page["boxes"]), 4)
        self.assertEqual(page["cols"], 2)


if __name__ == "__main__":
    unittest.main()
