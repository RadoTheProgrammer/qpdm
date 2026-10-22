import csv
import tempfile
import unittest
from pathlib import Path

from deck_order import MODES, read_csv, reorder_history


class DeckOrderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.history_path = self.root / "history.csv"
        self.stats_path = self.root / "stats.csv"
        self.history_fields = ["", "Status", "Datetime"]
        self.history_rows = [
            {"": "Studied_P2", "Status": "0", "Datetime": "added"},
            {"": "Studied_P2", "Status": "2", "Datetime": "reviewed"},
            {"": "P1_Switzerland", "Status": "0", "Datetime": "unrelated"},
            {"": "France_P2", "Status": "0", "Datetime": "added"},
            {"": "France_D2", "Status": "0", "Datetime": "added"},
            {"": "France_C2", "Status": "0", "Datetime": "added"},
            {"": "Canada_P2", "Status": "0", "Datetime": "added"},
            {"": "Canada_D2", "Status": "0", "Datetime": "added"},
            {"": "Canada_C2", "Status": "0", "Datetime": "added"},
            {"": "Spain_P2", "Status": "0", "Datetime": "added"},
            {"": "Spain_D2", "Status": "0", "Datetime": "added"},
            {"": "Spain_C2", "Status": "0", "Datetime": "added"},
        ]
        self._write_csv(self.history_path, self.history_fields, self.history_rows)
        self._write_csv(
            self.stats_path,
            ["Pays", "Autres"],
            [
                {"Pays": "France", "Autres": "10"},
                {"Pays": "Canada", "Autres": "20"},
                {"Pays": "Spain", "Autres": "30"},
            ],
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    @staticmethod
    def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def test_reorders_only_current_new_target_cards_and_makes_backup(self) -> None:
        original_bytes = self.history_path.read_bytes()

        countries, backup_path = reorder_history(
            self.history_path,
            self.stats_path,
            seed=5,
        )

        self.assertEqual(backup_path.read_bytes(), original_bytes)
        fields, rows, _, _ = read_csv(self.history_path)
        self.assertEqual(fields, self.history_fields)
        target_ids = [
            row[""]
            for row in rows
            if row[""] in {f"{country}_{mode}" for country in countries for mode in MODES}
        ]
        self.assertEqual(
            target_ids,
            [f"{country}_{mode}" for country in countries for mode in MODES],
        )
        self.assertEqual(rows[0], self.history_rows[0])
        self.assertEqual(rows[1], self.history_rows[1])
        self.assertEqual(rows[2], self.history_rows[2])

    def test_dry_run_does_not_modify_history(self) -> None:
        original_bytes = self.history_path.read_bytes()

        countries, backup_path = reorder_history(
            self.history_path,
            self.stats_path,
            seed=5,
            dry_run=True,
        )

        self.assertEqual(len(countries), 3)
        self.assertIsNone(backup_path)
        self.assertEqual(self.history_path.read_bytes(), original_bytes)

    def test_seed_makes_order_repeatable(self) -> None:
        first_order, _ = reorder_history(
            self.history_path,
            self.stats_path,
            seed=12,
            dry_run=True,
        )
        second_order, _ = reorder_history(
            self.history_path,
            self.stats_path,
            seed=12,
            dry_run=True,
        )

        self.assertEqual(first_order, second_order)


if __name__ == "__main__":
    unittest.main()
