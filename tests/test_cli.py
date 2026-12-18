import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer.cli import main


def make_log_line(
    *,
    ip: str,
    status: int,
    endpoint: str = "/",
    hour: int = 0,
) -> str:
    return (
        f'{ip} - - [01/Jun/2026:{hour:02d}:00:00 +0000] '
        f'"GET {endpoint} HTTP/1.1" {status} 100 "-" "curl/8.4.0"\n'
    )


class CommandLineTests(unittest.TestCase):
    def test_bundled_quick_start_runs_as_a_module(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-m", "log_analyzer", "sample-data/access.log"],
            cwd=root, text=True, capture_output=True, check=True,
        )
        self.assertIn("Total lines:       12", result.stdout)
        self.assertIn("Valid requests:    10", result.stdout)
        self.assertIn("Invalid lines:     2", result.stdout)
        self.assertIn("Unique IPs:        4", result.stdout)
        self.assertIn("4xx responses:     2", result.stdout)
        self.assertIn("5xx responses:     1", result.stdout)
        self.assertIn("Error rate:        30.00%", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_prints_report_for_valid_file(self) -> None:
        content = (
            make_log_line(
                ip="203.0.113.10",
                status=200,
                endpoint="/products",
                hour=1,
            )
            + make_log_line(
                ip="203.0.113.20",
                status=404,
                endpoint="/login",
                hour=2,
            )
            + "malformed line\n"
        )

        with TemporaryDirectory() as temporary_directory:
            log_path = Path(temporary_directory) / "access.log"
            log_path.write_text(content, encoding="utf-8")

            standard_output = StringIO()

            with redirect_stdout(standard_output):
                exit_code = main([str(log_path)])

        output = standard_output.getvalue()

        self.assertEqual(exit_code, 0)
        self.assertIn("Access Log Report", output)
        self.assertIn("Valid requests:    2", output)
        self.assertIn("Invalid lines:     1", output)
        self.assertIn("Error rate:        50.00%", output)
        self.assertIn("/products", output)
        self.assertIn("/login", output)
        self.assertIn("01:00", output)
        self.assertIn("02:00", output)

    def test_returns_error_for_missing_file(self) -> None:
        missing_path = Path("/path/that/does/not/exist/access.log")
        standard_error = StringIO()

        with redirect_stderr(standard_error):
            exit_code = main([str(missing_path)])

        self.assertEqual(exit_code, 2)
        self.assertIn("could not read", standard_error.getvalue())
        self.assertIn(str(missing_path), standard_error.getvalue())

    def test_returns_error_when_path_is_a_directory(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            standard_error = StringIO()

            with redirect_stderr(standard_error):
                exit_code = main([temporary_directory])

        self.assertEqual(exit_code, 2)
        self.assertIn("could not read", standard_error.getvalue())


if __name__ == "__main__":
    unittest.main()