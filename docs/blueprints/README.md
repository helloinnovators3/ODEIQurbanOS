# ODEI Quant platform blueprints

These documents establish the product-specific documentation home for ODEI Quant in this repository. They are based on the two supplied OIPTECH Word blueprints dated 3 December 2026.

## Source documents

1. [ODEI Quant Complete Platform Blueprint — Version 1.0](ODEI_QUANT_PLATFORM_BLUEPRINT_V1.md) — the original product, architecture, module, security, regulatory, commercial and delivery baseline.
2. [ODEI Quant Complete Platform Blueprint — Version 2.0 enhancements](ODEI_QUANT_PLATFORM_BLUEPRINT_V2.md) — mandatory platform-wide MAC, MAD, environment-variable governance, Vercel synchronization, demo-data and autonomous-testing requirements.

Version 2.0 is an enhancement to Version 1.0, not a replacement. All Version 1.0 requirements remain in force unless Version 2.0 explicitly extends them. The source documents describe a proposed target state; they are not evidence that the application or any module has been implemented.

## Project identity

The supplied Version 2.0 blueprint names the product **ODEI Quant**, owned by Open Innovations Platforms and Technologies (OIPTECH), within the ODEI Multi-Ecosystem. The GitHub repository currently retains the URL/repository slug `ODEIQurbanOS`; the product documentation and product identity use **ODEI Quant** as required by the blueprint.

## Current implementation truth

- Product module baseline: 24 modules (OQ-01 through OQ-24).
- Verified built modules: 0.
- In-progress modules: 0.
- Remaining modules: 24.
- The MAC, MAD, secure Vercel synchronization, demo-data manager and autonomous test orchestration are required capabilities, not implemented features.
- The initial delivery principle is research, backtesting and paper trading first. Live-money execution remains separately gated.

See [Product Requirements](../PRODUCT_REQUIREMENTS.md), [Module Register](../MODULE_REGISTER.md) and [Roadmap](../../ROADMAP.md) for the repository's operational tracking.
