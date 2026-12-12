# Data contract — draft foundation

**Status:** Required semantics for future import; no dataset or parser has been validated.

## Raw input and provenance

Retain an immutable raw export outside Git. Record dataset ID, source (MT5 broker/server or Twelve Data account/source as appropriate), instrument symbol and contract metadata, export time, source timezone and timestamp convention, requested interval, date range, format, byte count, and SHA-256 content hash. Record any transformation version and resulting hash. Do not put credentials or sensitive account details in manifests.

## Normalized candle record

At minimum: instrument, source, timeframe, `open_at_utc`, `close_at_utc`, open/high/low/close, volume if supplied, completeness status, and source row reference. Treat time intervals as half-open `[open_at_utc, close_at_utc)`. Clarify whether source timestamps mark open or close before conversion; never infer that silently. Store UTC times unambiguously, retaining the original timestamp and timezone interpretation in provenance.

## Availability and alignment

- Give each raw and derived value an `available_at_utc`. A finalized candle's values are available no earlier than its close, plus any documented publication or acquisition delay. If delay is unknown, mark it unknown and do not claim latency-sensitive feasibility.
- A 15M observation at `t` may use a 1H or 4H value only when that higher-timeframe value's availability time is no later than `t`. Require explicit bar boundaries; do not fill a closed higher-timeframe value backward into its own interval.
- Partial candles must be flagged and kept separate from finalized bars. Their values require their own observation time and cannot masquerade as final OHLC values.
- Candidate levels and features inherit the latest availability time of all their inputs, including any confirmation bars.

## Quality and costs

Define a deterministic duplicate policy per dataset, preserve rejected rows, and report conflicting duplicates. Detect missing bars and irregular spacing without inventing replacement prices; any fill or resampling needs a versioned rule and audit trail. Keep spread, bid/ask, commission, swap, and slippage fields with their source and availability where supplied. Mark unavailable costs explicitly; do not report executable profit when required costs cannot be estimated under an approved assumption.

## Versioning and validation

Hash raw bytes and each normalized dataset version. Record parser version, timezone mapping, filtering, and corrections. Validate timestamp ordering, positive interval duration, OHLC consistency, duplicate keys, gaps, partial rows, and impossible values; report counts and examples. A dataset is usable for experiments only after its validation report and limitations are recorded.
