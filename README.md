# Selective Evolution

Selective Evolution is a planned, reproducible quantitative trading research system. Its initial focus is whether horizontal support and resistance candidates are useful for defined XAUUSD trading setups. The project is in **Phase 0: documentation foundation**. No Rust application or validated research results exist yet.

## Initial scope

- Rust stable, Windows 10 x64, MSVC toolchain; CPU-only on an Intel Core i7 with 8 GB RAM.
- Offline historical-data import first. MT5 and Twelve Data are possible sources, subject to data inspection and provenance records.
- Level detection on 1H and 4H; entry observation on 15M. Horizontal support and resistance and the rejection setup are the first research branches.
- The supplied Pine script is preserved at `baselines/sr_confluence_engine.pine`. Its claims and candidate quality are unverified; its SHA-256 is recorded in `PROJECT_STATE.md`.
- No live trade execution.

## Project records

Read `AGENTS.md` for Codex instructions, `PROJECT_STATE.md` for current status, and `PROJECT_LOG.md` for dated history. The scientific boundaries are in `docs/CONSTITUTION.md`; research and data rules are in `docs/RESEARCH_PROTOCOL.md` and `docs/DATA_CONTRACT.md`. `docs/COLLABORATION_PROTOCOL.md` explains task handoffs and review.

The repository is the shared record. Proposed definitions of rejection, success, costs, and thresholds require separate approval before implementation.
