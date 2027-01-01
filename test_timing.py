import unittest
from timing import compare


def run(*observations):
    return compare(dict(source=s, event_id=k, received_ns=t)
                   for s, k, t in observations)


class TimingTests(unittest.TestCase):
    def test_out_of_order_duplicate(self):
        m, gaps = run(("A","x",5000000), ("B","x",3000000), ("A","x",1000000))
        self.assertEqual(gaps, [2])
        self.assertEqual(m["duplicates"], 1)

    def test_missing(self):
        m, gaps = run(("A","x",0), ("B","y",0))
        self.assertEqual(gaps, [])
        self.assertEqual((m["only_a"], m["only_b"]), (1, 1))
        self.assertNotIn("median_ms", m)

    def test_tie_and_negative(self):
        m, gaps = run(("A","x",0), ("B","x",0), ("B","y",0), ("A","y",2000000))
        self.assertEqual((m["ties"], m["b_first"], m["median_ms"]), (1,1,-1))
        self.assertAlmostEqual(m["p95_ms"], -.1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            run(("C","x",1))
