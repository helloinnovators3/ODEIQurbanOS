# ODEIQurbanOS Identity, Tenant and Policy Decision Contract

**Status:** Architecture-neutral security contract draft.  
**Applies to:** OQ-01, OQ-02, OQ-03, OQ-04, OQ-18, MAC/MAD and all tenant-aware services.  
**Approval:** Product owner, identity/security, privacy, independent risk/compliance and operations approval remains outstanding.

This contract defines trust boundaries and testable authorization semantics without selecting an identity provider, application framework, token format, policy engine, database, cloud or deployment topology. ODEI ID is the intended ecosystem identity integration point, but its API, assurance levels and service agreements must be confirmed before integration.

## 1. Trust model

1. **Authentication is not authorization.** A valid login/session proves an authenticated principal; it does not grant every requested action.
2. **Server-established context is authoritative.** The server validates issuer, signature/introspection, audience, expiry, revocation, authentication time and assurance, then resolves actor, tenant, workspace and environment from trusted identity and membership records.
3. **Caller scope is a claim to verify, never an authority.** Tenant/workspace IDs in URLs, headers, request bodies, browser storage or agent prompts cannot override server-established context.
4. **Deny by default.** Unknown action, resource, role, policy version, jurisdiction, environment, stale membership or unavailable policy service is denied or challenged.
5. **Least privilege and purpose limitation.** Every permit is bound to actor, tenant, workspace, action, resource, environment, request digest and declared purpose.
6. **Separation of duties.** The requester cannot approve their own high-risk operation. Approval is exact-parameter, time-limited and independently auditable.
7. **No self-elevation.** AI agents, delegated services, API keys and browser controls cannot create roles, expand scope, bypass MFA or grant themselves approval.
8. **Reauthorization at execution.** Every privileged command rechecks the policy decision and approval server-side immediately before mutation.

## 2. Authenticated actor context

A trusted actor context contains:
- immutable subject and actor/service-principal references;
- tenant and workspace memberships resolved by the server;
- issuer, audience, session reference and authentication method;
- authentication time, issued/expiry times, revocation/session status;
- MFA and assurance level, including step-up result where required;
- active role/attribute references and policy version;
- environment and permitted purpose;
- delegation chain and originating human principal for service/agent work.

Tokens are audience-restricted and short-lived. Refresh, revocation, session termination and key rotation must be supported. Credentials and raw tokens are never copied into logs, audit events, MAD or browser-local preferences. Workload identities should be preferred over static service credentials where supported.

## 3. Authorization request and policy decision

Every authorization request names the exact actor, tenant, workspace, action, resource type/reference, environment, purpose, risk classification, request-parameter digest and correlation ID.

A policy decision returns one of:
- `PERMIT`: narrowly scoped, short-lived permission;
- `DENY`: no action permitted;
- `CHALLENGE`: step-up authentication or additional evidence required;
- `REVIEW_REQUIRED`: independent human approval required.

A decision binds the exact actor, tenant, workspace, action, resource, environment and parameter digest. Any mutation to those values invalidates the decision. A permit expires quickly and has a single-use nonce for state-changing operations. A denied, challenged, expired or unknown decision cannot be treated as permit. Policy outages fail closed for privileged and financial operations.

## 4. Roles, attributes and high-risk actions

Role names are not sufficient by themselves. Enforcement evaluates:
- actor role and service-principal type;
- tenant/workspace membership and resource ownership;
- action and resource classification;
- environment, jurisdiction and product entitlement;
- authentication assurance, MFA and session age;
- separation-of-duties and independent approval;
- policy version, maintenance window and operational state.

High-risk operations require step-up authentication and, where dual control applies, an independent approver. Examples include production secret or key changes, privileged role assignment, environment synchronization, demo-data reset/removal outside an isolated test namespace, changes to risk limits, release/deployment approvals and any future live-execution enablement. The product owner and control owners must approve the actual classification matrix.

Break-glass access is disabled until an owner-approved procedure exists. If enabled later, it must be time-bound, scoped, reason-coded, independently alerted, fully audited and reviewed after use; it cannot disable immutable audit or risk controls.

## 5. Approval record and separation of duties

An approval record binds requester, approver, tenant/workspace, action, resource, environment, parameter digest, reason, policy version, issue/expiry time and approval outcome. The approver must be a distinct eligible principal with the required authority and assurance. Self-approval, approval replay, altered parameters, expired approval and approval outside the assigned scope are rejected.

Approval does not replace execution-time authorization. The execution service independently re-evaluates actor status, policy, scope, expiry and nonce immediately before the action.

## 6. Audit and privacy

Security audit events are append-only and tamper-evident under an approved retention policy. Record:
- event ID, event time, actor/service, originating human principal where delegated;
- tenant/workspace, environment, action and resource reference;
- authorization decision, policy version, approval references and outcome;
- reason codes, correlation/causation references and source application;
- authentication assurance and step-up outcome where relevant.

Never record passwords, access tokens, API secrets, private keys, full payment credentials or unnecessary personal/financial payloads. Audit data itself is access-controlled, retained and deleted only under approved legal/retention policy. MAD receives redacted evidence projections, not credentials or unrestricted audit payloads.

## 7. MAC/MAD and autonomous-agent application

MAC is a privileged client, not an authority. Every write routes through server-side authorization and exact-action approvals. Hiding a button is not a security control. MAD is read-only and derives status from verified evidence. A dashboard user cannot edit status counters to claim a module is Built.

An autonomous agent acts only through a registered service identity with a bounded delegated scope. Its tool request includes the originating human principal where applicable, task/purpose, permitted resource set and correlation ID. Delegation cannot exceed the human principal's approved authority; the model cannot mint credentials, modify policy, approve its own request or reuse a previous user's context.

## 8. Required negative and acceptance scenarios

1. Missing, invalid, expired, revoked or wrong-audience sessions are rejected.
2. Caller-supplied tenant/workspace values cannot override authenticated membership.
3. Cross-tenant, cross-workspace and cross-environment resource access is denied.
4. Authentication success without the required role/attribute does not permit the action.
5. Missing MFA/assurance for a high-risk action produces challenge or denial.
6. Policy service outage, unknown action or unknown policy version fails closed.
7. A policy permit cannot be replayed, used after expiry or reused with altered parameters.
8. Requester self-approval and approver scope mismatch are rejected.
9. Delegated agents cannot exceed the originating principal's scope or self-elevate.
10. Revoked membership/session is enforced on the next privileged command.
11. Secrets and raw tokens are absent from audit events, MAD projections and test logs.
12. Break-glass cannot suppress audit, bypass independent risk or silently persist beyond expiry.
13. Every permit/deny/challenge/review result is correlated to an auditable decision and policy version.
14. Browser-only preferences, disabled controls and UI visibility never authorize server operations.

## 9. Parallel module boundaries

| Modules/capabilities | Contract responsibilities |
|---|---|
| OQ-01 | Tenant/workspace registry and trusted request context |
| OQ-02 | Authentication integration, sessions, MFA, memberships and service identities |
| OQ-03 | Role/permission administration, approval workflow and privileged operations |
| OQ-04 | Jurisdiction applicability, compliance policy and audit/retention requirements |
| OQ-18 | Independent risk authorization and exact-intent execution gates |
| MAC/MAD | Privileged client and read-only evidence projection |
| OQ-22/OQ-24 | Tenant-scoped API clients, delegated partner identities and enterprise isolation |

## 10. Explicit non-claims and approvals

This is a contract and test baseline, not an implemented identity provider, ODEI ID connector, session service, policy engine, role manager, approval workflow or audit platform. No legal entity, jurisdiction policy, role matrix, MFA provider, token standard, cryptographic key service or production architecture is selected. Production authorization requires security and product-owner approval plus independent risk/compliance and operations acceptance.

Module accounting remains unchanged until actual functionality is merged and passes the relevant acceptance criteria.


## 11. Machine-readable v1 package

The [contracts package](../../contracts/README.md) contains the versioned JSON Schema, synthetic fixtures and conformance tests. Production adapters must validate trusted identity assertions and repeat authorization, expiry, scope, MFA, separation-of-duties and audit controls on the server. Passing these tests does not establish an ODEI ID integration or production identity service.
