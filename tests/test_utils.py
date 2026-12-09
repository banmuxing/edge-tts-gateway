import unittest

from app.services.edge import speed_to_rate
from app.utils import normalize_edge_parameter


class UtilityTests(unittest.TestCase):
    def test_normalize_rate(self):
        self.assertEqual(normalize_edge_parameter("10", "+0%", "%"), "+10%")
        self.assertEqual(normalize_edge_parameter("-20%", "+0%", "%"), "-20%")
        self.assertEqual(normalize_edge_parameter(None, "+0%", "%"), "+0%")

    def test_openai_speed_mapping(self):
        self.assertEqual(speed_to_rate(1.0), "+0%")
        self.assertEqual(speed_to_rate(1.2), "+20%")
        self.assertEqual(speed_to_rate(0.5), "-50%")
        self.assertEqual(speed_to_rate(2.0), "+100%")
        self.assertEqual(speed_to_rate(None), "+0%")


if __name__ == "__main__":
    unittest.main()
