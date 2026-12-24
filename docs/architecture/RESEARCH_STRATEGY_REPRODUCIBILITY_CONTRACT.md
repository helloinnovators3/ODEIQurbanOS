# ODEIQurbanOS Research, Strategy and Reproducibility Contract

**Status:** Architecture-neutral research contract draft.  
**Applies to:** OQ-07 Technical Analysis, OQ-08 Quant Research Lab, OQ-09 AI Quant Engine, OQ-10 Strategy Studio, OQ-12 Arbitrage Engine and OQ-13 Backtesting Engine.  
**Approval:** Product owner, quant research, architecture, data licensing, security, independent risk/compliance and operations approvals remain outstanding.

This contract defines reproducible research artifacts and safe strategy boundaries. It does not choose a language, runtime, framework, notebook, data vendor, model provider, database or execution platform. It does not authorize live trading or investment advice.

## 1. Research provenance and reproducibility

Every indicator, feature, signal, experiment and backtest must identify immutable inputs:
- dataset reference, version and content digest;
- source/venue/instrument identifiers and data entitlement classification;
- event time, receive time, sequence, timezone, calendar and correction lineage;
- transformation, feature and indicator formula versions;
- strategy code/artifact digest and parameter digest;
- engine/runtime compatibility version;
- transaction-cost model version (fees, spread, slippage, financing, borrow, latency and market impact where applicable);
- deterministic seed and run configuration;
- source event watermark and evaluation cutoff.

If any material input is missing, mutable or unavailable, the run is not reproducible and cannot be accepted as a verified result.

## 2. Technical analysis and indicator definitions — OQ-07

An indicator definition records stable ID/version, formula/version, required fields, instrument/timeframe applicability, warm-up period, window/parameters, output units, precision/rounding, missing-data behavior, session/calendar semantics and availability rule (bar-close or intrabar).

Signals must declare whether they are based on completed bars or intrabar observations. A close-based indicator cannot consume the final close before that bar is complete. Corrections and corporate actions require explicit versioned recomputation; they must not silently mutate historical outputs.

## 3. Strategy version and sandbox — OQ-10

A strategy version is immutable and includes:
- author/service principal and review state;
- source/artifact digest and runtime compatibility;
- typed parameter schema with defaults, bounds, units and cross-field constraints;
- permitted instruments, timeframes and required data fields;
- indicator/feature and dataset dependencies;
- entry/exit/sizing logic version and deterministic seed policy;
- risk assumptions and declared maximum resource budgets;
- sandbox capability declaration.

The strategy sandbox has **no network access, no arbitrary filesystem access, no secret access, no broker/exchange credentials and no direct order-submission capability**. Strategy output is a typed research signal or order intent only. It cannot issue an executable order or independent risk approval. Every proposed order intent must pass identity, policy and independent risk checks before the paper OMS.

## 4. AI-assisted research — OQ-09

AI may explain, summarize, classify and propose research hypotheses, indicators or strategy drafts. Its outputs are labelled AI-generated, carry source citations/provenance and model/prompt/evaluation version references, and remain reviewable. AI cannot silently alter an approved strategy version, fabricate market data, override source entitlements, bypass sandbox limits, approve its own strategy, or call live execution.

AI-generated code and parameters undergo the same static analysis, sandbox, deterministic fixture tests, backtest validation and human review as other strategy artifacts. Confidence scores are not risk limits or evidence of predictive validity.

## 5. Backtest run — OQ-13

A backtest request binds strategy version and code digest, typed parameter set and digest, immutable dataset snapshot and digest, indicator/feature versions, engine/runtime version, trading calendar/timezone, start/end cutoffs, deterministic seed and cost-model version.

Results record source references, run status, sample/trade counts, exposure, turnover, fees, gross/net returns, drawdown and formula/annualization definitions, warnings and limitations. Tests must detect look-ahead, survivorship, stale data, missing bars, duplicate events, timezone errors, incorrect corporate-action treatment and cost-model omissions. Results are historical simulations, not forecasts or guarantees.

## 6. Arbitrage opportunity monitoring — OQ-12

An opportunity compares timestamped, entitled and sufficiently deep observations across identified venues. The estimate records gross spread, fees, spread crossing, slippage, latency, funding/borrow, depth, quote freshness, FX conversion where applicable, estimated net edge, uncertainty and expiry.

An opportunity is not an executable order. It is rejected or marked unavailable if any quote is stale, venue/instrument mapping is uncertain, entitlements are missing, depth is insufficient, costs are unknown or net edge is non-positive after approved assumptions. No atomic cross-venue execution guarantee is implied. Execution remains disabled until independent controls, venue semantics, funding and operational approval are complete.

## 7. Required negative and acceptance scenarios

1. Dataset, strategy, parameter, engine, feature and cost-model references are immutable and digest-bound.
2. Missing data provenance, entitlement or source watermark blocks research use.
3. No future event, incomplete bar close or later correction leaks into an earlier signal/backtest decision cutoff.
4. Look-ahead and survivorship-bias fixtures are detected.
5. Strategy parameter type, unit, bounds and cross-field constraints are enforced.
6. Strategy runtime cannot access network, arbitrary files, secrets, broker credentials or direct order APIs.
7. Strategy/AI cannot mint risk approvals or promote its own draft to approved.
8. AI output is labelled and traced to source/model/prompt/evaluation references.
9. Backtest cannot run without explicit fees, spread, slippage and financing/borrow assumptions where relevant.
10. Identical immutable inputs and seed reproduce the same result digest within the declared deterministic tolerance.
11. Arbitrage estimate fails closed on stale quotes, missing entitlements, insufficient depth, unknown costs or non-positive net edge.
12. No signal or opportunity can bypass independent risk authorization and paper OMS.
13. Results disclose sample limitations and do not claim guaranteed future performance.

## 8. Parallel ownership boundaries

| Modules | Shared responsibility |
|---|---|
| OQ-05 / OQ-06 | Licensed source data, event-time provenance, quality and entitlements |
| OQ-07 | Versioned indicator and signal calculation semantics |
| OQ-08 | Immutable datasets, feature lineage, experiment reproducibility |
| OQ-09 | Bounded AI research assistance and output provenance |
| OQ-10 | Immutable strategy version, typed parameters and sandbox |
| OQ-12 | Multi-venue opportunity calculation and net-cost model |
| OQ-13 | Deterministic backtest engine contract and bias tests |
| OQ-18 | Independent risk authorization remains outside research/strategy authority |

## 9. Explicit non-claims and approvals

This is a research contract and test baseline, not an implemented quant research engine, strategy runtime, AI agent, arbitrage engine or backtester. No market-data provider, strategy marketplace, AI model, broker, venue, runtime or production technology is selected. Provider licensing, investment-advice perimeter, strategy review and any execution authority require separate approval.

Module accounting remains unchanged until actual functionality is merged and passes the relevant acceptance criteria.


## 10. Machine-readable v1 package

The [contract package](../../contracts/README.md) contains the versioned schema, synthetic fixtures and conformance tests. Production research services must preserve immutable source provenance and reproduce the no-lookahead, sandbox, entitlement and cost-model checks server-side. Passing these tests does not establish a production quant or strategy runtime.
