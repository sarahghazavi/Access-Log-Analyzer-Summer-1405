import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer.report import (
    BasicReport,
    build_basic_report,
    build_basic_report_from_file,
)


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


class BasicReportTests(unittest.TestCase):
    def test_builds_basic_statistics(self) -> None:
        lines = [
            make_log_line(ip="203.0.113.10", status=200),
            make_log_line(ip="203.0.113.10", status=404),
            make_log_line(ip="203.0.113.20", status=500),
            make_log_line(ip="203.0.113.30", status=503),
            "malformed log line\n",
        ]

        report = build_basic_report(lines)

        self.assertEqual(report.total_lines, 5)
        self.assertEqual(report.valid_requests, 4)
        self.assertEqual(report.invalid_lines, 1)
        self.assertEqual(report.unique_ips, 3)
        self.assertEqual(report.client_error_count, 1)
        self.assertEqual(report.server_error_count, 2)
        self.assertEqual(report.total_error_count, 3)
        self.assertAlmostEqual(report.error_rate, 75.0)
        self.assertEqual(report.top_endpoints, (("/", 4),))
        self.assertEqual(report.hourly_requests[0], 4)
        self.assertEqual(sum(report.hourly_requests), 4)

    def test_invalid_lines_are_excluded_from_error_rate(self) -> None:
        lines = [
            make_log_line(ip="203.0.113.10", status=200),
            make_log_line(ip="203.0.113.20", status=400),
            "broken line\n",
            "another broken line\n",
        ]

        report = build_basic_report(lines)

        self.assertEqual(report.valid_requests, 2)
        self.assertEqual(report.invalid_lines, 2)
        self.assertAlmostEqual(report.error_rate, 50.0)

    def test_empty_input_has_zero_error_rate(self) -> None:
        report = build_basic_report([])

        self.assertEqual(report.valid_requests, 0)
        self.assertEqual(report.error_rate, 0.0)
        self.assertEqual(report.top_endpoints, ())
        self.assertEqual(report.hourly_requests, (0,) * 24)

    def test_reads_report_from_file(self) -> None:
        content = (
            make_log_line(ip="203.0.113.10", status=200)
            + make_log_line(ip="203.0.113.20", status=404)
            + "invalid line\n"
        )

        with TemporaryDirectory() as temporary_directory:
            log_path = Path(temporary_directory) / "access.log"
            log_path.write_text(content, encoding="utf-8")

            report = build_basic_report_from_file(log_path)

        self.assertEqual(report.total_lines, 3)
        self.assertEqual(report.valid_requests, 2)
        self.assertEqual(report.invalid_lines, 1)
        self.assertEqual(report.unique_ips, 2)
        self.assertEqual(report.client_error_count, 1)

    def test_calculates_top_endpoints_and_hourly_distribution(self) -> None:
        lines = [
            make_log_line(
                ip="203.0.113.10",
                status=200,
                endpoint="/products",
                hour=0,
            ),
            make_log_line(
                ip="203.0.113.11",
                status=200,
                endpoint="/products",
                hour=1,
            ),
            make_log_line(
                ip="203.0.113.12",
                status=401,
                endpoint="/login",
                hour=1,
            ),
            make_log_line(
                ip="203.0.113.13",
                status=200,
                endpoint="/",
                hour=23,
            ),
            make_log_line(
                ip="203.0.113.14",
                status=200,
                endpoint="/health",
                hour=23,
            ),
            make_log_line(
                ip="203.0.113.15",
                status=500,
                endpoint="/health",
                hour=23,
            ),
            "malformed line\n",
        ]

        report = build_basic_report(lines)

        self.assertEqual(
            report.top_endpoints,
            (
                ("/health", 2),
                ("/products", 2),
                ("/", 1),
                ("/login", 1),
            ),
        )
        self.assertEqual(len(report.hourly_requests), 24)
        self.assertEqual(report.hourly_requests[0], 1)
        self.assertEqual(report.hourly_requests[1], 2)
        self.assertEqual(report.hourly_requests[23], 3)
        self.assertEqual(sum(report.hourly_requests), 6)

    def test_limits_top_endpoints_to_ten(self) -> None:
        lines: list[str] = []

        for rank in range(12):
            request_count = 12 - rank
            endpoint = f"/endpoint-{rank:02d}"

            for _ in range(request_count):
                lines.append(
                    make_log_line(
                        ip=f"203.0.113.{rank + 1}",
                        status=200,
                        endpoint=endpoint,
                    )
                )

        report = build_basic_report(lines)

        self.assertEqual(len(report.top_endpoints), 10)
        self.assertEqual(report.top_endpoints[0], ("/endpoint-00", 12))
        self.assertEqual(report.top_endpoints[-1], ("/endpoint-09", 3))

    def test_report_is_immutable(self) -> None:
        report = BasicReport(
            total_lines=1,
            valid_requests=1,
            invalid_lines=0,
            unique_ips=1,
            client_error_count=0,
            server_error_count=0,
            top_endpoints=(("/", 1),),
            hourly_requests=(1,) + (0,) * 23,
        )

        with self.assertRaises(AttributeError):
            report.total_lines = 2  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()