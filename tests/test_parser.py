import unittest
from datetime import datetime, timezone

from log_analyzer.parser import parse_log_line


class ParseLogLineTests(unittest.TestCase):
    def test_parses_valid_combined_log_line(self) -> None:
        line = (
            '62.175.167.52 - - [01/Jun/2026:00:00:00 +0000] '
            '"GET /products HTTP/1.1" 200 9496 "-" '
            '"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"'
        )

        entry = parse_log_line(line)

        self.assertIsNotNone(entry)
        assert entry is not None

        self.assertEqual(entry.ip, "62.175.167.52")
        self.assertEqual(
            entry.timestamp,
            datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(entry.method, "GET")
        self.assertEqual(entry.endpoint, "/products")
        self.assertEqual(entry.protocol, "HTTP/1.1")
        self.assertEqual(entry.status, 200)
        self.assertEqual(entry.response_bytes, 9496)
        self.assertEqual(entry.referer, "-")
        self.assertEqual(
            entry.user_agent,
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        )

    def test_converts_missing_response_size_to_none(self) -> None:
        line = (
            '203.0.113.42 - - [01/Jun/2026:09:14:22 +0000] '
            '"GET /products/1877 HTTP/1.1" 200 - "-" "curl/8.4.0"'
        )

        entry = parse_log_line(line)

        self.assertIsNotNone(entry)
        assert entry is not None
        self.assertIsNone(entry.response_bytes)

    def test_returns_none_for_malformed_line(self) -> None:
        line = "this is not a valid access log line"

        entry = parse_log_line(line)

        self.assertIsNone(entry)

    def test_returns_none_for_invalid_ip_address(self) -> None:
        line = (
            'invalid-ip - - [01/Jun/2026:00:00:00 +0000] '
            '"GET / HTTP/1.1" 200 100 "-" "curl/8.4.0"'
        )

        entry = parse_log_line(line)

        self.assertIsNone(entry)

    def test_returns_none_for_invalid_timestamp(self) -> None:
        line = (
            '203.0.113.42 - - [99/Jun/2026:00:00:00 +0000] '
            '"GET / HTTP/1.1" 200 100 "-" "curl/8.4.0"'
        )

        entry = parse_log_line(line)

        self.assertIsNone(entry)


if __name__ == "__main__":
    unittest.main()