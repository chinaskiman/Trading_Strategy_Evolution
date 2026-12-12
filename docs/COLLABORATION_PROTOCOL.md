# ChatGPT–Codex collaboration protocol

GitHub is the persistent shared record. ChatGPT, Codex, and the Project Director must not assume access to one another's conversation history or automatic message delivery.

## Start of each Codex session

Read `AGENTS.md`, `PROJECT_STATE.md`, and `PROJECT_LOG.md`; inspect the active branch and working tree; read the relevant issue/task and dependent decisions. Check current repository state before acting on a pasted handoff.

## Task record

Use a GitHub issue with a unique ID, author, responsible agent, objective, context, scope, exclusions, acceptance criteria, scientific constraints, status, and links to dependencies, decisions, commits, and pull requests. A pasted instruction is input to a task, but the issue and repository documents are the durable handoff.

## Implementation and review

Work on a feature branch. Open a pull request for independent review. The report must include task ID; starting and resulting commit IDs; summary and files changed; commands and actual check results; verified observations, assumptions, and proposals; limitations and blockers; questions and approval decisions; and next action. Review comments and approved decisions should be linked from the issue and recorded in the appropriate repository documents.

## Decision control

Separate scientific decisions from engineering decisions using `docs/decisions/`. A scientific proposal affecting objectives, labels, thresholds, or evaluation gates requires Project Director approval before implementation. Engineering choices can be made within approved scope, but record consequential tradeoffs. If reviewers disagree, document the disagreement and proposed resolution; do not silently treat either view as a verified result.

## State and history

`PROJECT_STATE.md` summarizes current status, active branch/task, blockers, and handoff. `PROJECT_LOG.md` is chronological and includes files, reasons, commands, results, and next steps. Update both when meaningful work changes the project. Preserve failed experiments and negative review findings.
