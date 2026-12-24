# OQ-06 market-intelligence event contract foundation

**Status:** architecture-neutral event metadata contract and deterministic validator; not a production ingestion or news service.

## Implemented

- Versioned event envelope with tenant/workspace scope.
- Source record, SHA-256 content digest, transformation version and source-rights reference.
- Event categories for market, company, earnings, macroeconomic, regulatory, geopolitical, corporate-action and credit events.
- Publication and observation timestamps with ordering checks.
- Impact and sentiment labels with explicit unknown values.
- Optional instrument references, geographic scope and permitted-use list.
- Retention deadline metadata and strict rejection of unknown fields.
- Detached validated output to prevent callers mutating the input through the returned object.

## Licensing and safety boundary

The contract stores event metadata and a short normalized summary only. It does not ingest full article text, prove that a source-rights reference is valid, grant display/AI/redistribution rights, establish sentiment truth, or provide investment recommendations. Consumers must verify the referenced entitlement against the trusted OQ-05 rights authority before displaying, researching, training, deriving or redistributing any source material. AI-generated classifications are untrusted annotations and must be traceable to their model/version and evaluation policy.

## Files

- [Schema](../../contracts/schemas/market-intelligence-event-v1.message.schema.json)
- [Synthetic fixture](../../contracts/fixtures/market-intelligence-event-v1.valid-messages.json)
- [Runtime validator](../../src/odeiqurbanos/intelligence/events.py)
- [Tests](../../tests/test_market_intelligence_events.py)
