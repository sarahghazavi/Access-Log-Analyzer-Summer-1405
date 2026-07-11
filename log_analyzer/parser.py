import ipaddress
import re
from datetime import datetime

from log_analyzer.models import LogEntry


LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) '
    r'(?P<ident>\S+) '
    r'(?P<auth_user>\S+) '
    r'\[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<endpoint>\S+) (?P<protocol>HTTP/\d(?:\.\d)?)" '
    r'(?P<status>\d{3}) '
    r'(?P<response_bytes>\d+|-) '
    r'"(?P<referer>(?:[^"\\]|\\.)*)" '
    r'"(?P<user_agent>(?:[^"\\]|\\.)*)"'
)

TIMESTAMP_FORMAT = "%d/%b/%Y:%H:%M:%S %z"


def parse_log_line(line: str) -> LogEntry | None:
    clean_line = line.rstrip("\r\n")
    match = LOG_PATTERN.fullmatch(clean_line)

    if match is None:
        return None

    try:
        ip = str(ipaddress.ip_address(match.group("ip")))
        timestamp = datetime.strptime(
            match.group("timestamp"),
            TIMESTAMP_FORMAT,
        )
        status = int(match.group("status"))

        raw_response_bytes = match.group("response_bytes")
        response_bytes = (
            None
            if raw_response_bytes == "-"
            else int(raw_response_bytes)
        )
    except (ValueError, OverflowError):
        return None

    return LogEntry(
        ip=ip,
        timestamp=timestamp,
        method=match.group("method"),
        endpoint=match.group("endpoint"),
        protocol=match.group("protocol"),
        status=status,
        response_bytes=response_bytes,
        referer=match.group("referer"),
        user_agent=match.group("user_agent"),
    )