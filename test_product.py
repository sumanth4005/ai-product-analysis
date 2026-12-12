import unittest

from concise_mode import concise, split_sentences
from experiment import kpi_gaps, sample_size_two_proportions, two_proportion_ztest


class TestConciseMode(unittest.TestCase):
    LONG = ("Step one is to unplug the device. " * 3 + "Wait thirty seconds before plugging it in. "
            "Never open the case while it is plugged in. " + "This is extra background detail. " * 10)

    def test_respects_budget_and_keeps_safety(self):
        out = concise("how do I restart the device", self.LONG, max_words=25)
        self.assertLessEqual(len(out.split()), 25)
        self.assertIn("Never open the case", out)

    def test_short_answer_unchanged(self):
        self.assertEqual(concise("q", "Short answer.", 60), "Short answer.")

    def test_split_keeps_abbreviations(self):
        self.assertEqual(len(split_sentences("Open 7 a.m. to 10 p.m. daily. Call us.")), 2)


class TestExperiment(unittest.TestCase):
    def test_sample_size_reasonable(self):
        n = sample_size_two_proportions(0.18, 0.15)
        self.assertTrue(2000 < n < 3000)

    def test_ztest_detects_large_difference(self):
        _, p = two_proportion_ztest(180, 1000, 100, 1000)
        self.assertLess(p, 0.001)

    def test_kpi_gaps_loaded(self):
        self.assertEqual(len(kpi_gaps()), 5)


if __name__ == "__main__":
    unittest.main()
