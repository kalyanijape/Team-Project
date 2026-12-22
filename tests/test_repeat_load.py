import csv
import tempfile
import unittest
from pathlib import Path

import duckdb

from monthly_loader_module import load_monthly_complaints


class TestRepeatLoad(unittest.TestCase):

    def test_same_csv_loaded_twice_no_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            csv_path = Path(temp) / "KJSL_complaints_2025_11.csv"
            db_path = Path(temp) / "test.duckdb"

            with open(csv_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["complaint_id", "complaint_type"])
                writer.writerow(["C001", "Water"])
                writer.writerow(["C002", "Sewer"])

            first_result = load_monthly_complaints(
                str(csv_path), str(db_path)
            )

            second_result = load_monthly_complaints(
                str(csv_path), str(db_path)
            )

            self.assertEqual(first_result["status"], "SUCCESS")
            self.assertEqual(
                second_result["status"], "SKIPPED_ALREADY_LOADED"
            )

            con = duckdb.connect(str(db_path), read_only=True)
            count = con.execute(
                "SELECT COUNT(*) FROM complaints"
            ).fetchone()[0]
            con.close()

            self.assertEqual(count, 2)


if __name__ == "__main__":
    unittest.main()
