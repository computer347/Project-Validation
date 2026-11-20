# Method Ledger (Project-Validation)

Every new session: use the **builder** skill and read `SPEC.md` and `PROGRESS.md` first (and `DEPENDENCIES.md`), then run `python3 tools/check_state.py`.

- State check: `python3 tools/check_state.py`
- Run / test: added in Phase 1 (`uv run ledger …`, `uv run pytest`)
- Config: `harness/ledger_harness/config.py` (planned)
- Pre-commit hook: `git config core.hooksPath tools/hooks`

After a fresh clone, run `git config core.hooksPath tools/hooks` (the hook setting is per clone).

Rules: ask Mike before assuming anything about the environment or open decisions; never scrape without asking Mike; open sources and pasted material only, no SSRN; check https://github.com/public-apis/public-apis when choosing data sources. Retroactive records are labelled retroactive. Killed projects stay visible. Quote command and output for every "done" claim.
