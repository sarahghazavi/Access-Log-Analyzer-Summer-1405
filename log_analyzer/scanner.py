from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from log_analyzer.parser import parse_log_line


@dataclass(frozen=True, slots=True)
class ScanSummary:
    total_lines: int
    valid_lines: int
    invalid_lines: int


def scan_log_lines(lines: Iterable[str]) -> ScanSummary:
    total_lines = 0
    valid_lines = 0
    invalid_lines = 0

    for line in lines:
        total_lines += 1

        if parse_log_line(line) is None:
            invalid_lines += 1
        else:
            valid_lines += 1

    return ScanSummary(
        total_lines=total_lines,
        valid_lines=valid_lines,
        invalid_lines=invalid_lines,
    )


def scan_log_file(path: str | Path) -> ScanSummary:
    log_path = Path(path)

    with log_path.open(
        mode="r",
        encoding="utf-8",
        errors="replace",
    ) as log_file:
        return scan_log_lines(log_file)