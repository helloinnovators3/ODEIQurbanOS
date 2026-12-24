# ODEIQurbanOS AI Model Governance Contract

**Status:** Architecture-neutral lifecycle evidence contract and synthetic conformance tests; not a production model registry or AI runtime.  
**Applies to:** OQ-09 AI Quant, OQ-04 Compliance & Governance, OQ-18 Risk Engine, MAC/MAD and any module that consumes AI output.

## Purpose

Make model governance explicit across inventory, evaluation, independent approval, continuous monitoring and incident response. The contract is designed to keep AI advisory and bounded. It does not grant AI identity authority, policy mutation, financial approval, risk override, broker connectivity, order submission, payment or custody authority.

## Lifecycle evidence

1. **ModelInventoryRecord:** immutable model/version digest, provider, human owner, use case, risk tier, data classification, permitted tools, forbidden capabilities and environment.
2. **ModelEvaluation:** version-bound evaluation suite/results, data-rights confirmation, security review, limitations and outcome.
3. **ModelApproval:** independent approver, requester, exact model/evaluation digests, approved use case/environment and expiry.
4. **ModelMonitoringEvent:** drift, data quality, policy violations, human review and continue/restrict/suspend/rollback decision.
5. **ModelIncident:** severity, category, containment, remediation owner and lifecycle status.

## Mandatory invariants

- Unknown model versions, risk tiers, providers or policy states fail closed.
- Model artifacts and evaluation evidence are digest-bound; mutable aliases such as "latest" are insufficient.
- Data rights must be confirmed before evaluation or deployment using licensed/confidential sources.
- Requesters cannot approve their own models.
- High-risk and prohibited use cases require rejection or separately approved controls; this contract does not grant approval authority.
- Drift, failed data quality or policy violations cannot be recorded as a continue decision.
- High/critical incidents require containment evidence.
- AI cannot submit orders, override risk/compliance, access credentials, mutate policy or move payments/custody assets.
- Production deployment is outside the permitted environments in this contract and remains gated by product, security, legal, privacy, risk and operations approval.

## Contract package

- Schema: [ai-model-governance-v1.message.schema.json](../../contracts/schemas/ai-model-governance-v1.message.schema.json)
- Synthetic fixtures: [ai-model-governance-v1.valid-messages.json](../../contracts/fixtures/ai-model-governance-v1.valid-messages.json)
- Conformance tests: [test_ai_model_governance_contract.py](../../tests/test_ai_model_governance_contract.py)

The tests validate selected cross-field invariants with Python's standard library. They are not a full JSON Schema validator, model evaluation system, policy engine, approval workflow, monitoring runtime or production incident service.
