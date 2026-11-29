#!/usr/bin/env python3
"""Read-only Debian/Ubuntu dpkg package-history viewer."""
import argparse, csv, gzip, json, re, sys
from datetime import datetime
from pathlib import Path

PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (install|upgrade|remove|purge) (.+)$")

def parse_log(text):
    events = []
    for line_no, line in enumerate(text.splitlines(), 1):
        m = PATTERN.match(line.strip())
        if not m:
            continue
        stamp, action, rest = m.groups()
        parts = rest.split()
        if not parts:
            continue
        try:
            when = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        old = parts[1] if len(parts) > 1 and parts[1] != "<none>" else ""
        new = parts[2] if len(parts) > 2 and parts[2] != "<none>" else ""
        events.append({"timestamp": when.isoformat(sep=" "), "action": action,
                       "package": parts[0], "old_version": old,
                       "new_version": new, "line": line_no})
    return events

def read_log(path):
    if not path.is_file():
        raise FileNotFoundError(f"log file not found: {path}")
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as f:
        return parse_log(f.read())

def summary(events):
    counts = {a: sum(e["action"] == a for e in events) for a in ("install", "upgrade", "remove", "purge")}
    return {"events": len(events), "packages": len({e["package"] for e in events}), "actions": counts}

def self_test():
    sample = ("2026-11-29 10:00:00 install curl:amd64 <none> 8.5.0\n"
              "2026-11-29 10:02:00 upgrade curl:amd64 8.5.0 8.6.0\n"
              "2026-11-29 10:03:00 remove oldpkg:all 1.0 <none>\n"
              "2026-11-29 10:04:00 status installed curl:amd64 8.6.0\n")
    rows = parse_log(sample)
    assert len(rows) == 3 and rows[1]["old_version"] == "8.5.0"
    assert summary(rows)["actions"]["remove"] == 1
    print("apttrail self-test: OK")

def main():
    p = argparse.ArgumentParser(description="Read and summarize Debian/Ubuntu dpkg history.")
    p.add_argument("log", nargs="?", default="/var/log/dpkg.log")
    p.add_argument("--package", help="case-insensitive package substring")
    p.add_argument("--since", help="include events on/after YYYY-MM-DD")
    p.add_argument("--json", action="store_true")
    p.add_argument("--csv", action="store_true")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
        return 0
    try:
        rows = read_log(Path(a.log))
        if a.package:
            rows = [r for r in rows if a.package.casefold() in r["package"].casefold()]
        if a.since:
            cutoff = datetime.strptime(a.since, "%Y-%m-%d").date()
            rows = [r for r in rows if datetime.fromisoformat(r["timestamp"]).date() >= cutoff]
        if a.json:
            print(json.dumps({"summary": summary(rows), "events": rows}, indent=2))
        elif a.csv:
            w = csv.DictWriter(sys.stdout, fieldnames=["timestamp", "action", "package", "old_version", "new_version", "line"])
            w.writeheader(); w.writerows(rows)
        else:
            for r in rows:
                versions = " -> ".join(x for x in (r["old_version"], r["new_version"]) if x) or "-"
                print(f'{r["timestamp"]}  {r["action"]:<7} {r["package"]:<28} {versions}')
            print(json.dumps(summary(rows)))
        return 0
    except (OSError, ValueError) as e:
        print(f"apttrail: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
