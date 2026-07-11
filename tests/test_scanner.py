import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer.scanner import scan_log_file, scan_log_lines


VALID_LINE = (
    '62.175.167.52 - - [01/Jun/2026:00:00:00 +0000] '
    '"GET /products HTTP/1.1" 200 9496 "-" '
    '"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"\n'
)


class ScanLogTests(unittest.TestCase):
    def test_counts_valid_and_invalid_lines(self) -> None:
        lines = [
            VALID_LINE,
            "this line is malformed\n",
            VALID_LINE,
        ]

        summary = scan_log_lines(lines)

        self.assertEqual(summary.total_lines, 3)
        self.assertEqual(summary.valid_lines, 2)
        self.assertEqual(summary.invalid_lines, 1)

    def test_scans_a_file(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            log_path = Path(temporary_directory) / "access.log"
            log_path.write_text(
                VALID_LINE + "broken line\n",
                encoding="utf-8",
            )

            summary = scan_log_file(log_path)

        self.assertEqual(summary.total_lines, 2)
        self.assertEqual(summary.valid_lines, 1)
        self.assertEqual(summary.invalid_lines, 1)


if __name__ == "__main__":
    unittest.main()