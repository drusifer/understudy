#!/usr/bin/env python3
"""Turn the Debian security tracker into advisories for the packages your farm has installed.

usage: advisories.py <release> <hosts.jsonl> [--tracker FILE] > advisories.jsonl

  <release>      the Debian release the Pis run, by codename (trixie, bookworm, ...)
  <hosts.jsonl>  what collect.sh wrote; only advisories for the source packages found there are kept
  --tracker FILE read the tracker JSON from FILE instead of downloading it (https://security-tracker.debian.org)

One JSON line per CVE and source package:
  {"cve": "CVE-2025-0001", "source": "openssl", "status": "resolved", "fixed": "3.5.5-1~deb13u1", "summary": "..."}
`fixed` is null while the release has no fix yet (status "open"). The tracker's own `urgency` is not written: the farm
play ignores it (owner decision 13). Entries that do not affect the release (fixed "0",
or status "undetermined") are left out. Reads the network only to download the tracker; writes nothing but stdout.
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path

TRACKER = "https://security-tracker.debian.org/tracker/data/json"
TIMEOUT = 300


def installed_sources(hosts_path: str) -> set[str]:
    lines = Path(hosts_path).read_text(encoding="utf-8").splitlines()
    return {json.loads(line)["source"] for line in lines if line.strip()}


def load_tracker(path: str | None) -> dict:
    if path:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    with urllib.request.urlopen(TRACKER, timeout=TIMEOUT) as response:
        return json.load(response)


def advisories(tracker: dict, release: str, sources: set[str]):
    for source in sorted(sources & tracker.keys()):
        for cve, entry in sorted(tracker[source].items()):
            if not cve.startswith("CVE-"):
                continue
            found = entry.get("releases", {}).get(release)
            if not found or found["status"] not in ("open", "resolved"):
                continue
            fixed = found.get("fixed_version")
            if fixed == "0":
                continue  # never affected this release
            yield {"cve": cve, "source": source, "status": found["status"], "fixed": fixed,
                   "summary": entry.get("description", "")}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("release")
    parser.add_argument("hosts")
    parser.add_argument("--tracker")
    args = parser.parse_args(argv)
    tracker = load_tracker(args.tracker)
    if not any(args.release in cve.get("releases", {}) for per in tracker.values() for cve in per.values()):
        sys.stderr.write(f"advisories: the tracker has no release {args.release!r}\n")
        return 2
    for row in advisories(tracker, args.release, installed_sources(args.hosts)):
        sys.stdout.write(json.dumps(row, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
