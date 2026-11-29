# Security Policy

## Reporting a vulnerability

Do not publish credentials, exploit details, or sensitive user data in public issues or pull requests. Report suspected vulnerabilities privately to the repository maintainers through GitHub's private vulnerability reporting feature, if enabled, or another verified private channel supplied by the maintainers.

## Secure development expectations

- Never commit secrets or real personal/production data.
- Validate and authorize every privileged operation on the server side.
- Apply least privilege and tenant/data-boundary checks.
- Log security-relevant administrative actions without logging secrets.
- Treat demo data as untrusted test data and isolate it from production records and workflows.
- Require tests for authorization, isolation, and destructive operations.
- Keep dependencies and supported runtimes patched.

This is an initial policy. Supported versions and response timelines will be added when release and operations requirements are approved.
