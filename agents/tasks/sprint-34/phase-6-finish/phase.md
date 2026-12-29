# Phase 6: Fetch script and finish (UND-126b, UND-131)

**Goal**: The owner can fetch threat data with one script, run the finished play offline from committed fixtures, and read a guide in the owner's words.

## Acceptance criteria

- UND-126b AC1-2: `examples/farm/threats.py <advisories.jsonl> > threats.jsonl` fetches EPSS (batched), KEV (one file) and the NVD vector (one CVE at a time, throttled; optional `NVD_API_KEY`), writes one row per CVE with the as-of date, exits 0, 1 (a source named on stderr, no partial file) or 2 (usage), like `collect.sh`; its tests run on saved responses. This task may slip; the guide then says the script is pending.
- UND-131 AC1-4: `examples/farm/farm.yaml` (and `choose_chain.yaml`) pass `understudy check`; the shipped sample runs offline with `--replay=examples/farm/sample/replay`; fixtures are small and invented and include at least two nodes, one workload with a replica and one without, one KEV CVE, one CVE with no fix, one ambiguous vector, one patch scoring below zero and one defaulted input; one end-to-end test checks the whole report row by row against a hand-computed file; all props have defaults and are documented; the stage declares every file's columns.
- Whole-run tests are only three: the end-to-end run, one run refused with several problems from several files, one run with nothing to patch.
- UND-131 AC5-7: a guide in the owner's words (assets, attack surface, chain, controls, patch cost, break-even; how to read the report and `notes.txt`; maturity anchors; `today`; the replay command; file formats; both known limits; the `chain` column is the worst CVE's chain; how to produce the inputs with `collect.sh`, `advisories.py`, `threats.py`); `docs/DOMAIN.md` glossary words; `docs/CHANGELOG.md`; `bobp make lint` (including ShellCheck) and `bobp make test` pass; the suite adds no live Jev or network call.
- Gate tasks: `bobp make check` green; commit `Phase 6: ...`.

## Constraints

- The repo is public: no real hostname, account, address or household value in any tracked file; gitleaks passes.
- The committed replay capture (`sample/replay`) needs one live Jev read to record: it is made on the invented fixtures only, with the owner's `TYPESAFE_API_KEY` and go-ahead, flagged to the owner at the close of Phase 5 (see S34-6.2).

## Dependencies

- Phases 1 to 5 committed. UND-126b is independent of the rest of the phase.
