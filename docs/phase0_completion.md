# Phase 0 — Completion record

Complete this record after running the checks in
[phase0_validation.md](phase0_validation.md). Use observed results only;
do not mark an unrun test as passed. Commit the completed record and
update the root roadmap at the end of Step 10.

## Environment

| Field | Actual value |
| --- | --- |
| Date | Pending |
| OS | Pending |
| Python version | Pending |
| uv version | Pending |
| Git commit tested | Pending |
| Lockfile committed | Pending |

## Verification results

| Check | Status / actual result |
| --- | --- |
| Python 3.12 locked environment sync | Pending |
| 8 new integration tests | Pending |
| Full pytest suite (number passed/failed/skipped) | Pending |
| Overall statement/branch coverage | Pending |
| Critical statistics modules coverage | Pending |
| Critical accounting/backtesting coverage | Pending |
| Ruff lint and format | Pending |
| Strict Mypy | Pending |
| Offline report demo | Pending |
| Clean-checkout import/tests/build | Pending |
| Source and wheel builds | Pending |
| GitHub Actions run URL / tested commit / configured jobs | Pending |
| README and ROADMAP reviewed | Pending |

## Historical smoke tests

Use the explicitly opted-in command in the validation guide. The
synthetic integration tests do not establish live Yahoo connectivity.

| Field | Equity | Crypto |
| --- | --- | --- |
| Symbol | AAPL | BTC-USD |
| Request start / end (exclusive) | Pending | Pending |
| Observed first / last session | Pending | Pending |
| Observations | Pending | Pending |
| Retrieval date, cache manifest identity/checksum | Pending | Pending |
| Second cache read matched | Pending | Pending |
| One accepted fill | Pending | Pending |
| Nine report artifacts produced | Pending | Pending |
| Outcome (pass / fail / deferred) | Pending | Pending |

If a provider/network issue blocks the live smoke tests, record the
error, the reason, a follow-up action, and whether the user explicitly
accepts deferring live verification. Do not record fabricated or cached
data as a successful live retrieval.

## Final acceptance

- [ ] Clean installation with committed lockfile demonstrated.
- [ ] Historical stock and crypto retrieval verified or explicitly deferred.
- [ ] Canonical data/Parquet cache validated.
- [ ] Calendar, adjustment, data-source and accounting assumptions documented.
- [ ] Statistics, buy-and-hold and long/short tests pass.
- [ ] Cash, positions, equity, execution timing and costs reconcile.
- [ ] Metrics and plots generated automatically.
- [ ] Offline full suite, quality gates and configured CI jobs pass.
- [ ] Root README and ROADMAP updated with actual outcomes.
- [ ] Outstanding limitations recorded and accepted.

**Unresolved limitations or deferred checks:** Pending.

**Phase 0 completion confirmation:** Pending.

**Next project after acceptance:** Project 01 — Pairs Trading
(training-only pair selection, correlation, cointegration, hedge ratio,
trailing spread Z-scores, causal entries/exits and out-of-sample reports).
