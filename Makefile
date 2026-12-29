# Understudy - the project's task front door (Python only: uv, unittest, ruff). See docs/SDLC.md.
#
# Adding a task: add a one-line target here with a `## description`; `bobp make help` lists them.

.PHONY: help install lock install-py install-browser lock-py test test-py test-coverage test-browser lint lint-sh check secrets security-scan security-scan-python hooks push run dashboard clean distclean

# Live targets (run) read API keys from .env (gitignored; `export NAME=value` lines);
# test never does, so it can never reach a paid or networked service.
LOAD_ENV = set -a; if [ -f .env ]; then . ./.env; fi; set +a;

help: ## List targets
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-16s %s\n", $$1, $$2}'

install: install-py ## Install dependencies exactly as locked (network on first setup)

lock: lock-py ## Refresh uv.lock from pyproject.toml (network)

install-py: ## Install the pinned Python environment from uv.lock (network on first setup)
	@if [ ! -f uv.lock ]; then uv lock --python 3.12.15; fi
	uv sync --locked

lock-py: ## Refresh uv.lock from pyproject.toml (network)
	uv lock --python 3.12.15

test: test-py ## Run the unit tests; ARGS="test_sketch*.py" runs only the files matching that pattern

install-browser: ## Add the optional browser-check tools (playwright; uses the system Chromium); a later 'install' removes them again (network)
	uv sync --locked --group browser

test-browser: ## Drive the console in a real Chromium (needs install-browser and /usr/bin/chromium or CHROMIUM=path); not part of check
	@.venv/bin/python -c "import playwright" 2>/dev/null || { echo "No playwright - run 'bobp make install-browser' first"; exit 1; }
	CHROMIUM=$(or $(CHROMIUM),/usr/bin/chromium) .venv/bin/python -m unittest discover -s tests/browser -p '$(if $(ARGS),$(ARGS),test_*.py)'

test-py: ## Run Python unit tests (ARGS="test_sketch*.py" runs only the files matching that pattern)
	@test -x .venv/bin/python || { echo "No .venv - run 'bobp make install' first"; exit 1; }
	.venv/bin/python -m unittest discover -s tests/python -p '$(if $(ARGS),$(ARGS),test_*.py)'

test-coverage: ## Run per-test coverage, then via re-indexes and writes coverage/via-test-quality-report.html (also .coverage and build/junit.xml; pytest runs the unittest tests)
	@test -x .venv/bin/python || { echo "No .venv - run 'bobp make install' first"; exit 1; }
	rm -f .via/index.db .via/index.db-shm .via/index.db-wal  # via kept symbols of deleted files; rebuild from scratch
	COVERAGE_CORE=ctrace .venv/bin/python -m pytest --cov=src --cov-context=test --junitxml=build/junit.xml tests/python
	via coverage report  # the project runs the tests (above); via re-indexes and reads the coverage files they wrote

run: ## Run the understudy command: ARGS="run coffee_week.yaml" | "check coffee_week.yaml" | "dashboard" | "run examples/household/household.yaml --with monarch=... --with amex=... --with amex_account=..."
	@$(LOAD_ENV) bin/understudy $(ARGS)

dashboard: ## Serve the operations console over .understudy/runs on 0.0.0.0:4180 (ARGS="--port 4180 --plays examples")
	@bin/understudy dashboard $(ARGS)

lint: ## ruff over the Python, then shellcheck over the shell scripts
	@test -x .venv/bin/ruff || { echo "No .venv - run 'bobp make install' first"; exit 1; }
	.venv/bin/ruff check src tests
	@$(MAKE) --no-print-directory lint-sh

lint-sh: ## shellcheck over every shell script git knows (found by shebang, so a new script is covered)
	@command -v shellcheck >/dev/null || { echo "shellcheck is not installed - 'sudo apt install shellcheck' or see https://github.com/koalaman/shellcheck#installing"; exit 1; }
	@files=$$(git ls-files --cached --others --exclude-standard | while read -r f; do [ -f "$$f" ] && head -n 1 "$$f" | grep -qE '^#!.*(sh|bash)( |$$)' && echo "$$f"; done); \
	echo "shellcheck: $$(echo $$files | wc -w) scripts"; \
	shellcheck $$files

secrets: ## gitleaks: every commit + uncommitted changes to tracked files
	@command -v gitleaks >/dev/null || { echo "gitleaks is not installed - see https://github.com/gitleaks/gitleaks#installing"; exit 1; }
	gitleaks git --no-banner --redact .
	gitleaks git --no-banner --redact --pre-commit .

security-scan-python: ## pip-audit over the locked Python dependencies (network); any advisory fails
	@test -x .venv/bin/pip-audit || { echo "No pip-audit - run 'bobp make install' first"; exit 1; }
	@mkdir -p build
	uv export --locked --no-emit-project --no-hashes --all-groups -o build/audit-requirements.txt
	.venv/bin/pip-audit -r build/audit-requirements.txt --no-deps --disable-pip

security-scan: secrets security-scan-python ## Secrets and dependency scans (network); clean before a release

hooks: ## Install the gitleaks pre-commit hook (.githooks/)
	git config core.hooksPath .githooks

check: lint secrets test ## Full gate: lint + secrets + test, cheapest first, so a failure shows in seconds

export MSG
push: check ## Commit everything (MSG="...") and push the current branch + its tags, after the full gate; never forced; ARGS="--dry-run" previews
	@scripts/push.sh $(ARGS)

clean: ## Remove build outputs and caches
	@mkdir -p build
	@find build -mindepth 1 -maxdepth 1 ! -name build.out -exec rm -rf {} +
	rm -rf coverage

distclean: clean ## Also remove the Python environment
	rm -rf .venv
