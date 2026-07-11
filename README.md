# Access Log Analyzer

A command-line tool written in Python for analyzing web server access logs in
Combined Log Format.

The program reads the input file line by line, safely skips malformed records,
and generates traffic and error statistics without loading the complete file
into memory.

## Features

- Parses Combined Log Format records
- Processes large files using streaming I/O
- Counts malformed lines without stopping execution
- Reports:
  - total input lines
  - valid requests
  - malformed lines
  - unique client IP addresses
  - 4xx response count
  - 5xx response count
  - total error rate
  - top 10 requested endpoints
  - request distribution by hour
- Displays a text-based hourly histogram
- Uses only the Python standard library
- Includes automated tests

## Requirements

- Python 3.11 or newer

No third-party package is required.

## Input format

The expected input is a web access log in Combined Log Format:

```text
203.0.113.42 - - [01/Jun/2026:09:14:22 +0000] "GET /products/1877 HTTP/1.1" 200 5324 "-" "Mozilla/5.0"
```

Malformed lines are ignored during statistical calculations and are counted
separately in the final report.

## Setup

Clone the repository and enter its directory:

```bash
git clone <repository-url>
cd access-log-analyzer
```

Creating a virtual environment is optional because the project has no external
dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Running the analyzer

Run the program from the repository root:

```bash
python -m log_analyzer path/to/access.log
```

Example:

```bash
python -m log_analyzer sample-data/access.log
```

Display command-line help:

```bash
python -m log_analyzer --help
```

## Example output

```text
Access Log Report
=================
Input file:        sample-data/access.log

Summary
-------
Total lines:       500,000
Valid requests:    495,044
Invalid lines:     4,956
Unique IPs:        4,001
4xx responses:     26,637
5xx responses:     24,438
Total errors:      51,075
Error rate:        10.32%

Top endpoints
-------------
 1. /                                      146,302
 2. /products                               87,685
 3. /api/search                             48,842
```

The complete output also contains all 24 hours and a proportional text
histogram.

## Running the tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Design decisions

### Streaming processing

The input file is iterated line by line. The implementation does not use
`read()`, `readlines()`, or a list containing the complete log file.

This keeps memory usage independent of the total number of log lines, except
for aggregated data such as unique IP addresses and endpoint counters.

### Malformed records

A malformed line returns `None` from the parser instead of raising an exception.
The reporting layer increments the invalid-line counter and continues with the
next record.

This behavior is important for real production logs, which can contain partial
or corrupted records.

### Error-rate calculation

The error rate is calculated as:

```text
(number of 4xx responses + number of 5xx responses)
--------------------------------------------------- × 100
              number of valid requests
```

Malformed lines are excluded from the denominator because they cannot be
confirmed as valid HTTP requests.

### Endpoint counting

Endpoints are counted using their exact request path. For example,
`/products/100` and `/products/200` are treated as separate endpoints.

No route normalization is performed in the base implementation.

### Hourly distribution

The hour is extracted from each record's timestamp, including its timezone
information. The report contains exactly 24 buckets, from `00:00` through
`23:00`.

### Deterministic ordering

Endpoints are ordered by request count in descending order. Endpoint name is
used as a secondary alphabetical sort key when counts are equal, making output
and tests deterministic.

## Problem encountered and solution

While validating the parser against the supplied dataset, 4,956 out of 500,000
lines did not match the expected Combined Log Format. Inspection showed that
these records were intentionally malformed entries, for example:
`garbage-144 <<< malformed line`.

Allowing one malformed record to terminate the application would make the tool
unreliable for real production logs. The parser was therefore designed to
return `None` for invalid records instead of raising an exception. The reporting
layer counts these lines separately and continues processing the rest of the
file.

A second concern was the size of the input file. Reading all records into a list
would unnecessarily increase memory usage. The analyzer instead iterates over
the file object directly and only retains aggregated counters in memory.

## Complexity

For `n` log lines:

* Time complexity: `O(n + e log e)`
* Memory complexity: `O(i + e)`

Where:

* `i` is the number of unique IP addresses
* `e` is the number of unique endpoints

The log records themselves are not retained in memory.

## Performance

On the supplied dataset:

* File size: approximately 55 MB
* Total lines: 500,000
* Processing time during development: approximately 5 seconds

Actual execution time depends on the machine and storage device.

## Project structure

```text
access-log-analyzer/
├── log_analyzer/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── models.py
│   ├── parser.py
│   ├── report.py
│   └── scanner.py
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_parser.py
│   ├── test_report.py
│   └── test_scanner.py
├── sample-data/
│   └── .gitkeep
├── .gitignore
└── README.md
```

The actual log file and archive are intentionally excluded from Git because
they are large input data files and may contain sensitive information.