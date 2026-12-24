# ODEIQurbanOS platform blueprints

These documents preserve the supplied source blueprints used to define requirements for the ODEIQurbanOS project. They are based on the two supplied OIPTECH Word blueprints dated 3 December 2026.

## Source documents

1. [ODEIQurbanOS Complete Platform Blueprint — Version 1.0](ODEIQURBANOS_PLATFORM_BLUEPRINT_V1.md) — the original product, architecture, module, security, regulatory, commercial and delivery baseline.
2. [ODEIQurbanOS Complete Platform Blueprint — Version 2.0 enhancements](ODEIQURBANOS_PLATFORM_BLUEPRINT_V2.md) — mandatory platform-wide MAC, MAD, environment-variable governance, Vercel synchronization, demo-data and autonomous-testing requirements.

Version 2.0 is an enhancement to Version 1.0, not a replacement. All Version 1.0 requirements remain in force unless Version 2.0 explicitly extends them. The source documents describe a proposed target state; they are not evidence that the application or any module has been implemented.

## Project identity

The canonical project and repository identity is **ODEIQurbanOS** (`https://github.com/helloinnovators3/ODEIQurbanOS`), owned by Open Innovations Platforms and Technologies (OIPTECH) within the ODEI Multi-Ecosystem. Original source blueprint titles and filenames are retained verbatim for provenance only; they do not define a different project name. The complete project architecture is maintained in [the ODEIQurbanOS visual architecture](../architecture/ODEIQURBANOS_COMPLETE_VISUAL_ARCHITECTURE.md).

## Current implementation truth

- Product module baseline: 24 modules (OQ-01 through OQ-24).
- Verified built modules: 0.
- In-progress modules: 0.
- Remaining modules: 24.
- The MAC, MAD, secure Vercel synchronization, demo-data manager and autonomous test orchestration are required capabilities, not implemented features.
- The initial delivery principle is research, backtesting and paper trading first. Live-money execution remains separately gated.

See [Product Requirements](../PRODUCT_REQUIREMENTS.md), [Module Register](../MODULE_REGISTER.md) and [Roadmap](../../ROADMAP.md) for the repository's operational tracking.

## Original Word source artifact provenance

The original supplied Word files remain preserved in the ChatGPT file library and were re-materialized and reverified for byte-level provenance on 2026-12-24. Their SHA-256 digests and sizes are recorded below so a later binary upload can be verified without altering the source files.

| Original source filename | Size (bytes) | SHA-256 |
|---|---:|---|
| `ODEI_Quant_Complete_Platform_Blueprint.docx` | 2365224 | `bef42d3e6ae42c9f13514e39a5db76b85ef0955ce7b8aa392099f0892d9008ec` |
| `ODEI_Quant_Complete_Platform_Blueprint_v2.0.docx` | 2163227 | `d21d56f30db56a20fbd85f87cc413e06a74f02580230f81bce62b251750a379c` |

**Repository status:** the Markdown documents above are the navigable engineering transcriptions currently committed here. The original DOCX binaries are not yet in the Git repository; the connected GitHub integration available for this work cannot upload binary file content. Do not treat the hashes as evidence that the originals have been committed. The exact source files were re-materialized on 2026-12-24 and their SHA-256 digests matched this manifest. They are still not committed to Git: the connected GitHub integration exposes text/blob operations but cannot transfer the multi-megabyte binary artifacts from the working container into the repository in this session. When a binary-capable repository upload path is available, place the unchanged files under `docs/source/blueprints/` and verify their hashes against this manifest.
