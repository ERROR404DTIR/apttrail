# apttrail

A read-only timeline for Debian and Ubuntu package changes. apttrail reads dpkg logs and turns install, upgrade, remove, and purge records into a filterable history.

## Why it exists

When an update changes system behaviour, the useful question is often what changed and when. apttrail answers that from existing logs; it never invokes apt or dpkg and never modifies the machine.

## Features

- Reads plain and gzip-compressed dpkg logs.
- Filters by package substring and date.
- Prints a compact timeline or exports JSON/CSV.
- Skips unrelated and unrecognized log lines.
- Uses only the Python standard library.

## Run

    python3 main.py
    python3 main.py /var/log/dpkg.log.1.gz --package openssl
    python3 main.py /var/log/dpkg.log --since 2026-11-01 --json
    python3 main.py /var/log/dpkg.log --csv > history.csv
    python3 main.py --self-test

The default input is /var/log/dpkg.log. Pass a readable path if permissions or log rotation require it.

## Example

    2026-11-29 10:00:00  install curl:amd64  -> 8.5.0
    2026-11-29 10:02:00  upgrade curl:amd64  8.5.0 -> 8.6.0

## Project layout

- main.py — parser, filters, renderers, and CLI.
- assets/apttrail.svg — animated project mark.
- .github/workflows/tests.yml — syntax and self-test checks.

## Safety and scope

The tool is read-only. It does not execute commands, install packages, or require root access if the log is readable. Unknown lines are skipped rather than guessed.

## Contributing

Open an issue with a short, anonymized log excerpt and the expected event output. Keep parser changes covered by the self-test.

## License

MIT — see LICENSE.
