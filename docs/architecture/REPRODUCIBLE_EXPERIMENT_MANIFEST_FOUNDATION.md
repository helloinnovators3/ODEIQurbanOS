# OQ-08 Reproducible Experiment Manifest Foundation

## Purpose
This research-only runtime validates immutable provenance for an experiment run. It binds a tenant/workspace to the exact dataset version and SHA-256 digest, upstream data-rights decision reference, strategy version and artifact digest, engine version, full Git commit, canonical parameters digest, random seed and time window.

## Deterministic identity
The canonical parameter digest uses sorted JSON keys, compact separators, UTF-8 and rejects non-finite numbers. A reproducibility key binds dataset digest, strategy digest, engine version, source commit, parameter digest, seed and environment. It is a comparison identity, not proof of identical outputs across different hardware or nondeterministic runtimes.

## Safety boundaries
- Requires trusted tenant/workspace values from the caller.
- Requires full Git commit and SHA-256 content digests.
- Rejects malformed, naive or reversed timestamps.
- Rejects non-JSON parameters and mismatched parameter hashes.
- Accepts only development, test and paper-simulation.
- Requires research-only mode and explicitly false execution authority.
- Carries a data-rights decision reference but does not verify the decision or provider licence.
- Does not execute strategies, persist manifests or authorize orders.

## Production gaps
Durable experiment storage, immutable artifact storage, licensed point-in-time data snapshots, reproducible compute images, dependency lockfiles/SBOMs, RNG implementation capture, deterministic numerical kernels, experiment comparison APIs, retention controls and authenticated API integration remain outstanding. OQ-08 remains formally Blocked.
