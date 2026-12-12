# Project instructions for Codex

This repository is the shared record for the Selective Evolution project. Read this file, `PROJECT_STATE.md`, `PROJECT_LOG.md`, `docs/COLLABORATION_PROTOCOL.md`, the active task, and relevant decisions before editing or preparing a handoff. Inspect the active branch and working tree. If a referenced file does not exist yet, record that fact rather than assuming its contents.

## Mission and boundaries

- Build a reproducible, lightweight, CPU-only quantitative trading research system in Rust for Windows. The initial research scope is XAUUSD horizontal support and resistance, with 1H and 4H level detection and 15M entry observation.
- Keep candidate detection, structural characteristics, subsequent market behaviour, and executable strategy evaluation separate.
- Treat reported indicator quality and all unmeasured performance as unverified. Never fabricate results or infer scientific thresholds from examples.
- Preserve original baselines byte-for-byte. Do not implement live trading execution or change scientific objectives without Project Director approval.
- Prevent look-ahead bias and leakage. Define point-in-time availability before multi-timeframe processing. Use chronological validation and protect untouched final test data.
- Keep credentials, account details, and sensitive data out of Git and project notes.

## Workflow

- Use GitHub issues for significant tasks, feature branches for implementation, and pull requests for independent review. Do not assume conversation histories are shared.
- Task briefs must include ID, author and responsible agent, objective, context, scope and exclusions, acceptance criteria, scientific constraints, status, and related work.
- Reports must state starting and resulting commits, changed files, commands and actual check results, assumptions, limitations, open questions, approvals needed, and recommended next action.
- Record approved scientific and engineering decisions separately in `docs/decisions/`. Mark proposals, assumptions, and verified observations distinctly.
- For every experiment, record hypothesis and falsification criterion, dataset ID and hash, code commit, configuration, evaluation period, seed if relevant, procedure, results, and limitations. Preserve failed experiments.
- Before changing a project, read `AGENTS.md` and `PROJECT_LOG.md` if present. Never overwrite an existing governance file. During an initial bootstrap, create missing governance files only when explicitly authorized by the Project Director; otherwise report what is missing and seek direction. Update `PROJECT_LOG.md` after meaningful changes with a dated entry covering files, reason, checks, result, and next steps.
- Update `PROJECT_STATE.md` when status, blockers, or handoff information changes. Keep it a current summary; keep `PROJECT_LOG.md` chronological.

See `docs/CONSTITUTION.md` and `docs/COLLABORATION_PROTOCOL.md` for the fuller project rules once those files exist.

