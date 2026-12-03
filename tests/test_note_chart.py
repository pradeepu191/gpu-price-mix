"""The chart in the note must be drawn from the published table, and the note's count must match it."""

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))

import note_chart  # noqa: E402


class NoteChartTests(unittest.TestCase):
    def setUp(self):
        self.rows = note_chart.read_rows(REPO / "notes" / "data" / "step_parts.csv")

    def test_ten_models_biggest_step_first(self):
        self.assertEqual(len(self.rows), 10)
        steps = [row["whole_step"] for row in self.rows]
        self.assertEqual(steps, sorted(steps, reverse=True))
        self.assertEqual(self.rows[0]["model"], "H100 NVL")

    def test_the_count_quoted_in_the_note(self):
        taken = "Price changed on cards that were taken"
        largest = [note_chart.largest_part(row) for row in self.rows]
        self.assertEqual(largest.count(taken), 7)
        self.assertEqual(largest.count("tie"), 1)
        self.assertEqual(largest.count("Cards entered or left the listings"), 2)


if __name__ == "__main__":
    unittest.main()
