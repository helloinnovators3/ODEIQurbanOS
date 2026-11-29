# Contributing to ODEIQurbanOS

## Working agreements

1. Start from a clearly stated requirement or tracked defect.
2. Keep changes focused and include tests for behavior changes.
3. Update documentation and `ROADMAP.md` whenever implementation status or requirements change.
4. Resolve inconsistencies across code, tests, configuration, and docs in the same change where practical.
5. Never claim a feature is complete without evidence from the default branch and passing acceptance checks.
6. Do not add secrets, credentials, personal data, or production datasets to the repository.

## Pull requests

- Explain the problem, approach, risks, and verification performed.
- Link the relevant requirement or issue.
- Include screenshots or examples only where they clarify user-facing changes.
- Ensure required CI checks pass and conflicts are resolved.
- Prefer squash merging for focused changes unless repository policy or project history calls for another method.
- Eligible, mergeable ULMS pull requests are intended to be merged autonomously, but repository protections, required reviews, checks, and unresolved safety/security concerns must be respected. Never bypass protections.

## Testing

Document the exact commands used and their results. If no test harness exists yet, say so explicitly; do not report tests as passing when they were not run.
