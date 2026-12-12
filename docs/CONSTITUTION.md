# Project constitution

## Mission

Develop a reproducible, lightweight system that can discover, test, and preserve useful market knowledge under human scientific supervision. Historical profitability alone is not evidence of future profitability.

## Scientific authority

The Project Director approves changes to scientific objectives, outcome definitions, and experimental gates. ChatGPT serves as Research Architect and independent scientific reviewer. Codex implements and reviews engineering choices and must challenge technically or scientifically flawed proposals. GitHub is the authoritative shared record; conversation memory is not a project record.

## Non-negotiable research rules

1. State falsifiable hypotheses and their rejection criteria before testing.
2. Record actual observations; never fabricate or imply unrun results.
3. Preserve original implementations as immutable, hashed baselines.
4. Separate candidate detection, structural characteristics, subsequent market behaviour, and executable trading outcomes after costs.
5. Use only information available at the time of each decision; prohibit look-ahead bias and leakage.
6. Use chronological validation, protect an untouched final test period, and account for repeated testing.
7. Preserve rejected experiments and limitations as well as successes.
8. Prefer simple, interpretable explanations and modest computational requirements.

## Engineering boundaries

Use Rust as the core language on Windows with CPU-only computation. Build incrementally, keep computations deterministic where practical, and test computational logic. Keep data and credentials out of Git. Do not implement live trading execution.

Unapproved definitions of rejection, acceptance, trade success, stops, targets, scoring, or thresholds remain open questions, not defaults.
