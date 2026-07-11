from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from log_analyzer.parser import parse_log_line


TOP_ENDPOINTS_LIMIT = 10


@dataclass(frozen=True, slots=True)
class BasicReport:
    total_lines: int
    valid_requests: int
    invalid_lines: int
    unique_ips: int
    client_error_count: int
    server_error_count: int
    top_endpoints: tuple[tuple[str, int], ...]
    hourly_requests: tuple[int, ...]

    @property
    def total_error_count(self) -> int:
        return self.client_error_count + self.server_error_count

    @property
    def error_rate(self) -> float:
        if self.valid_requests == 0:
            return 0.0

        return self.total_error_count / self.valid_requests * 100


def select_top_endpoints(
    endpoint_counts: Counter[str],
    limit: int = TOP_ENDPOINTS_LIMIT,
) -> tuple[tuple[str, int], ...]:
    ordered_endpoints = sorted(
        endpoint_counts.items(),
        key=lambda item: (-item[1], item[0]),
    )

    return tuple(ordered_endpoints[:limit])


def build_basic_report(lines: Iterable[str]) -> BasicReport:
    total_lines = 0
    valid_requests = 0
    invalid_lines = 0
    client_error_count = 0
    server_error_count = 0

    unique_ip_addresses: set[str] = set()
    endpoint_counts: Counter[str] = Counter()
    hourly_requests = [0] * 24

    for line in lines:
        total_lines += 1
        entry = parse_log_line(line)

        if entry is None:
            invalid_lines += 1
            continue

        valid_requests += 1
        unique_ip_addresses.add(entry.ip)
        endpoint_counts[entry.endpoint] += 1
        hourly_requests[entry.timestamp.hour] += 1

        if 400 <= entry.status <= 499:
            client_error_count += 1
        elif 500 <= entry.status <= 599:
            server_error_count += 1

    return BasicReport(
        total_lines=total_lines,
        valid_requests=valid_requests,
        invalid_lines=invalid_lines,
        unique_ips=len(unique_ip_addresses),
        client_error_count=client_error_count,
        server_error_count=server_error_count,
        top_endpoints=select_top_endpoints(endpoint_counts),
        hourly_requests=tuple(hourly_requests),
    )


def build_basic_report_from_file(path: str | Path) -> BasicReport:
    log_path = Path(path)

    with log_path.open(
        mode="r",
        encoding="utf-8",
        errors="replace",
    ) as log_file:
        return build_basic_report(log_file)