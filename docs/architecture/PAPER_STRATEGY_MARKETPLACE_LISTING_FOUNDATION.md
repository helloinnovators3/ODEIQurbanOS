# Paper Strategy Marketplace Listing Governance Foundation

## Purpose

This document describes the first OQ-21 technical foundation: validation and review lifecycle controls for a workspace-only, non-executable synthetic paper strategy listing. It is not a public marketplace, commercial marketplace, strategy execution service or legal licence.

## Implemented

Runtime: `src/odeiqurbanos/marketplace/paper_listing.py`

- `validate_paper_strategy_listing_manifest` validates strategy and immutable version references, a canonical SHA-256 artifact digest, owner and tenant/workspace scope, license reference/version, geography, risk-disclosure evidence and backtest evidence.
- Listings are restricted to `paper-simulation`, `PAPER_ONLY`, `WORKSPACE_ONLY`, and `execution_authority: false`.
- Allowed geographies are explicit unique ISO alpha-2 codes.
- `apply_paper_strategy_listing_transition` provides versioned, append-only review events:
  - `DRAFT` → `REVIEW_PENDING` via `SUBMIT_FOR_REVIEW`.
  - `REVIEW_PENDING` → `APPROVED` via `APPROVE`, requiring evidence and an independent approver/approval reference.
  - `APPROVED` → `SUSPENDED` via `SUSPEND`.
  - `SUSPENDED` → `APPROVED` via `REINSTATE`, requiring fresh evidence and independent approval.
  - Any non-terminal state may be moved to `RETIRED` via `RETIRE`.
- Stale versions, duplicate event references, malformed timestamps, invalid transitions, cross-workspace scope and attempts to grant live execution authority are rejected.
- Input manifests are not mutated.

## Deliberate non-features

- No public listings or cross-tenant distribution.
- No marketplace payments, subscriptions, commissions, refunds or revenue share.
- No execution authority, broker connectivity, live orders or automated strategy activation.
- No performance ranking, return claims, guarantees or investment recommendations.
- No verification of the referenced licence, backtest or approval by an external system.
- No durable storage, transactional concurrency, identity provider, reviewer queue or production audit store.

The manifest's licence and evidence references are declarations to be resolved by trusted services in a production implementation; this validator does not grant rights or prove that evidence is genuine.

## Production acceptance gates

OQ-21 remains blocked pending approved product scope, legal review of listing/distribution and intellectual-property terms, jurisdictional eligibility, seller onboarding and identity, moderation/review ownership, fee/tax/refund decisions, durable listing storage, audit and appeals, evidence verification, abuse controls and integration with billing. The listing foundation does not change the formal production module count.

## Verification

`tests/test_paper_strategy_marketplace_listing.py` covers scope and digest validation, paper-only/non-executable restrictions, independent approval, evidence requirements, suspension/reinstatement/retirement, stale versions, duplicate events and timestamp validation.
