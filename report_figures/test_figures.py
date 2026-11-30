"""Check that the figure code reads the same numbers the report states.

Run: python -m unittest test_figures   (needs the gitignored output files)
"""

import unittest

from sources import Sources


class ReportNumbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.src = Sources()

    def test_funnel(self) -> None:
        self.assertEqual([n for _, n in self.src.funnel()],
                         [360407, 354107, 95113, 50640, 40309, 39248, 9360])

    def test_confusion_checkpoint_1(self) -> None:
        c = self.src.confusion_cp1()
        self.assertEqual((c.tp, c.fn, c.fp, c.tn), (66, 22, 13, 266))
        self.assertAlmostEqual(c.f1, 0.790, places=3)

    def test_confusion_now(self) -> None:
        c = self.src.confusion_now()
        self.assertEqual((c.tp, c.fn, c.fp, c.tn), (274, 40, 26, 758))
        self.assertAlmostEqual(c.f1, 0.893, places=3)
        summary = self.src.gold_summary()["populations"]["all_articles"]["useful"]["f1"]
        self.assertAlmostEqual(c.f1, summary, places=9)

    def test_article_outcomes(self) -> None:
        c = self.src.article_outcomes()
        self.assertEqual((c["all found, every detail right"], c["all found"], c["some found"],
                          c["nothing found"], c["empty, correct"], c["empty, false items"]),
                         (87, 51, 124, 52, 758, 26))

    def test_scores(self) -> None:
        by_year = self.src.signal_json("results_summary.json")["headline_held_out"]
        loso = self.src.signal_json("loso_summary.json")["overall"]
        self.assertEqual((by_year["content"]["score"], by_year["frequency"]["score"]), (0, 3))
        self.assertEqual((loso["content"]["score"], loso["frequency"]["score"]), (11, 5))
        self.assertEqual((loso["content_wins"], loso["frequency_wins"], loso["ties"]), (9, 6, 7))

    def test_item_onset(self) -> None:
        items = self.src.signal_json("loso_items_summary.json")
        onset = next(c for c in items["comparisons"]
                     if c["candidate"] == "item_onset" and c["early_limit_week"] == -4)
        self.assertEqual((onset["content"]["score"], onset["frequency"]["score"]), (18, 5))
        self.assertEqual(items["calendar_reference"]["by_early_limit"]["-4"]["score"], 5)


if __name__ == "__main__":
    unittest.main()
