import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from log_analyzer.report import BasicReport, build_basic_report_from_file


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="log-analyzer",
        description=(
            "Read an access log line by line and print traffic statistics."
        ),
    )
    parser.add_argument(
        "log_file",
        type=Path,
        help="path to the access log file",
    )

    return parser


def format_report(report: BasicReport, source: Path) -> str:
    lines = [
        "Access Log Report",
        "=================",
        f"Input file:        {source}",
        "",
        "Summary",
        "-------",
        f"Total lines:       {report.total_lines:,}",
        f"Valid requests:    {report.valid_requests:,}",
        f"Invalid lines:     {report.invalid_lines:,}",
        f"Unique IPs:        {report.unique_ips:,}",
        f"4xx responses:     {report.client_error_count:,}",
        f"5xx responses:     {report.server_error_count:,}",
        f"Total errors:      {report.total_error_count:,}",
        f"Error rate:        {report.error_rate:.2f}%",
        "",
        "Top endpoints",
        "-------------",
    ]

    if report.top_endpoints:
        for rank, (endpoint, count) in enumerate(
            report.top_endpoints,
            start=1,
        ):
            lines.append(f"{rank:>2}. {endpoint:<35} {count:>10,}")
    else:
        lines.append("No valid requests found.")

    lines.extend(
        [
            "",
            "Hourly request distribution",
            "---------------------------",
        ]
    )

    maximum_hourly_count = max(report.hourly_requests, default=0)

    for hour, count in enumerate(report.hourly_requests):
        if maximum_hourly_count == 0:
            bar_length = 0
        else:
            bar_length = round(count / maximum_hourly_count * 30)

        bar = "#" * bar_length
        lines.append(f"{hour:02d}:00  {count:>10,}  {bar}")

    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = create_argument_parser()
    arguments = parser.parse_args(argv)
    log_path: Path = arguments.log_file

    try:
        report = build_basic_report_from_file(log_path)
    except OSError as error:
        reason = error.strerror or str(error)
        print(
            f"error: could not read '{log_path}': {reason}",
            file=sys.stderr,
        )
        return 2

    print(format_report(report, log_path))
    return 0