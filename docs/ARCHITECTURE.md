# Architecture — minimal proposal

**Status:** Proposed. No application modules are implemented.

## First implementation path

1. Import an offline XAUUSD export and retain source provenance and raw bytes outside Git.
2. Normalize bars to a documented UTC schema; validate duplicates, gaps, irregular intervals, and partial bars.
3. Produce point-in-time level candidates from an explicitly versioned source. Preserve the Pine file as an immutable reference; a Rust port requires a separate parity specification and tests.
4. Store candidates with availability time and provenance. Add behaviour labels only after their definitions are approved.
5. Run deterministic experiments from versioned data, configuration, and code. Add executable strategy evaluation only after costs and execution rules are approved.

## Module boundaries when code begins

`import` → `validate` → `candidate` → `features` → `behaviour` → `strategy` → `experiment`.

These are responsibilities, not a requirement for seven crates or a service architecture. Prefer one small Rust package until actual complexity justifies separation. Cache derived data by input hash and configuration. Keep data and results outside Git while recording hashes and manifests in experiments.

## Resource and deployment limits

Target Windows 10 x64, Intel Core i7, 8 GB RAM, and CPU-only operation. Prefer bounded memory use and local batch processing. Cloud AI may assist hypothesis review, but it does not replace deterministic computation, provenance, or human approval. No live trade execution is planned.
