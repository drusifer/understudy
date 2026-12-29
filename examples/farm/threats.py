#!/usr/bin/env python3
"""Fetch public threat data for the CVEs in an advisories file.

usage: threats.py <advisories.jsonl> > threats.jsonl

  <advisories.jsonl>  what advisories.py wrote; only its `cve` field is read

One JSON line per CVE, in the order first seen:
  {"cve": "CVE-2025-0001", "epss": 0.02, "known_exploited": false, "cvss_vector": "CVSS:3.1/AV:N/...", "as_of": "2026-12-26"}
`epss` and `cvss_vector` are null when the source does not know the CVE. `as_of` is today's date.

Sources, all public: EPSS (api.first.org, many CVEs per request), the CISA KEV catalog (one file) and the NVD
(one request per CVE, throttled: 5 requests per 30 seconds, 50 with an NVD_API_KEY in the environment, which is
sent only as a request header). The newest CVSS vector the NVD holds is kept (4.0, then 3.1, then 3.0).

Writes nothing but stdout, and only once every source has been read. Exit 0 on success; 1 when a source could not be
read (it is named on stderr and nothing is written); 2 on a usage error. This reveals the CVE ids, and so roughly
which source packages the farm runs, to those services; it sends no hostname or workload.
"""

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import date
from pathlib import Path

EPSS_URL = "https://api.first.org/data/v1/epss"
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
EPSS_BATCH = 100
NVD_DELAY = 6.0
NVD_DELAY_KEYED = 0.6
TIMEOUT = 60
VECTOR_KEYS = ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30")


class SourceError(Exception):
    def __init__(self, source: str, why: object):
        super().__init__(f"could not read {source}: {why}")


def fetch_json(url: str, headers: dict | None = None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def cve_ids(path: str) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return list(dict.fromkeys(json.loads(line)["cve"] for line in lines if line.strip()))


def read(source: str, fetch: Callable, url: str, shape: Callable, headers: dict | None = None):
    """One request, parsed by `shape`; any failure to fetch or to find the expected shape names the source."""
    try:
        return shape(fetch(url, headers) if headers else fetch(url))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as why:
        raise SourceError(source, why) from why


def epss_scores(ids: list[str], fetch: Callable) -> dict[str, float]:
    scores: dict[str, float] = {}
    for start in range(0, len(ids), EPSS_BATCH):
        url = f"{EPSS_URL}?" + urllib.parse.urlencode({"cve": ",".join(ids[start:start + EPSS_BATCH])})
        scores.update(read("EPSS", fetch, url, lambda body: {row["cve"]: float(row["epss"]) for row in body["data"]}))
    return scores


def kev_ids(fetch: Callable) -> set[str]:
    return read("KEV", fetch, KEV_URL, lambda body: {row["cveID"] for row in body["vulnerabilities"]})


def newest_vector(body: dict) -> str | None:
    for item in body["vulnerabilities"]:
        metrics = item["cve"].get("metrics", {})
        for key in VECTOR_KEYS:
            if metrics.get(key):
                return metrics[key][0]["cvssData"]["vectorString"]
    return None


def nvd_vectors(ids: list[str], fetch: Callable, sleep: Callable, environ) -> dict[str, str | None]:
    key = environ.get("NVD_API_KEY")
    headers = {"apiKey": key} if key else None
    delay = NVD_DELAY_KEYED if key else NVD_DELAY
    vectors = {}
    for number, cve in enumerate(ids):
        if number:
            sleep(delay)
        url = f"{NVD_URL}?" + urllib.parse.urlencode({"cveId": cve})
        vectors[cve] = read("NVD", fetch, url, newest_vector, headers)
    return vectors


def main(argv: list[str], fetch: Callable = fetch_json, sleep: Callable = time.sleep,
         today: Callable = date.today, environ=os.environ) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("advisories")
    args = parser.parse_args(argv)
    try:
        ids = cve_ids(args.advisories)
    except (OSError, ValueError, KeyError) as why:
        sys.stderr.write(f"threats: cannot read the advisories {args.advisories!r}: {why}\n")
        return 2
    try:
        scores, exploited, vectors = epss_scores(ids, fetch), kev_ids(fetch), nvd_vectors(ids, fetch, sleep, environ)
    except SourceError as why:
        sys.stderr.write(f"threats: {why}\n")
        return 1
    as_of = today().isoformat()
    for cve in ids:
        row = {"cve": cve, "epss": scores.get(cve), "known_exploited": cve in exploited,
               "cvss_vector": vectors[cve], "as_of": as_of}
        sys.stdout.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
