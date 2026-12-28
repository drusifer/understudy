# Phase 2: Threat data and the unpatchable list (UND-126a, UND-130)

**Goal**: Each patch carries its CVEs' EPSS, KEV flag and CVSS vector from a threat file, and CVEs with no fix are written apart.

## Acceptance criteria

- UND-126 AC1-6: EPSS, `known_exploited` and vector read from `threats`; a KEV CVE has threat frequency at least `kev_floor`; Debian `urgency` is read nowhere (a fixture whose urgency disagrees with its EPSS ranks by EPSS); a CVE with no threat row is scored at `unknown_epss`, has an empty `epss`, and is named in the notes; an unreadable EPSS is refused with every other input error before the run starts, and the CVSS vector shape (v3.0, v3.1, v4.0, with the four metrics) is checked in a `map.sql` beat, a malformed vector failing the run naming the CVE and value; the oldest `as_of` is available to the summary and a threat file older than `stale_days` gets a note.
- UND-130 AC1-4: `unpatchable.jsonl` has one row per (node, source, CVE) with no fixed version, in the stated order, none of it in patches or `cves_fixed`, a package with both kinds in both places, an empty list is an empty file.
- Smith nit 5: an unknown `--with` name exits 2 (existing behavior) and a bad `today` exits 1 from the SQL cast with a message naming the value; no CLI change.
- Gate tasks: `bobp make check` green; commit `Phase 2: ...`.

## Constraints

- Notes are written to an interim JSONL piece until `format: text` arrives in phase 5. Tests use a hand-written tiny threat file; `threats.py` is not needed yet.

## Dependencies

- Phase 1 committed.
