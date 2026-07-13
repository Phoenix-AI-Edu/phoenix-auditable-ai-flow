# Project Governance

This document defines how **Phoenix Auditable AI Workflow** is governed after public release. It is the authoritative operating policy for maintainers, reviewers and contributors. When another document conflicts with this policy, maintainers must stop the affected action and resolve the conflict through a governance pull request.

## 1. Mission and boundaries

The project exists to provide a local, Mock-first reference architecture for policy-aware, auditable and human-reviewed AI workflows.

The project is:

- an Apache-2.0 open-source reference implementation;
- a technical trust artifact maintained by Phoenix AI;
- a pathway to separately contracted Phoenix enterprise diagnostic, training and integration services.

The project is not:

- production-ready SaaS;
- an autonomous AI consultant;
- a compliance certification, legal opinion or investment service;
- a channel for free customer-specific architecture or consulting work.

The public and paid-service boundary is defined in [ENTERPRISE.md](ENTERPRISE.md). Phoenix trademarks are governed by [TRADEMARKS.md](TRADEMARKS.md).

## 2. Governance roles

One person may hold more than one role in an early-stage project, but every release must identify who performed each required approval.

| Role | Accountability | Required for |
|---|---|---|
| Accountable Owner | Mission, commercial boundary, final release and risk acceptance | Public releases, pricing/CTA changes, strategic direction |
| Lead Maintainer | Technical roadmap, code quality, contributor decisions | Merge approval, architecture decisions |
| Release Manager | Version, changelog, staging, artifact and rollback coordination | Every release |
| Security Maintainer | Private reports, threat triage and disclosure coordination | Security advisories and security-sensitive releases |
| Brand & Commercial Owner | Phoenix identity, trademark use, enterprise CTA and conversion measurement | Brand, UTM and enterprise-service changes |
| Community Moderator | Issue hygiene, conduct and contributor communication | Community operations |

Current role assignments and backups are recorded in [MAINTAINERS.md](MAINTAINERS.md). No person gains authority merely by editing that file; role changes require Owner approval and a reviewed pull request.

## 3. Decision authority

| Decision | Minimum approval |
|---|---|
| Typo, documentation clarification, test-only maintenance | One Maintainer |
| Non-breaking code change | One Maintainer and passing required checks |
| New dependency or dependency-license change | Lead Maintainer plus Security Maintainer |
| Public API, audit schema or policy-behavior change | Lead Maintainer plus recorded architecture decision |
| Security-sensitive change | Security Maintainer plus Lead Maintainer; private handling until disclosure is safe |
| Trademark, project name, CTA, UTM or enterprise boundary change | Brand & Commercial Owner plus Accountable Owner |
| Release publication | Release Manager, Lead Maintainer, Security Maintainer and Accountable Owner |
| Legal policy or license change | Accountable Owner with recorded human legal approval |

Maintainers must not approve their own high-risk changes without an independent reviewer. If required approval is unavailable, the decision remains on hold.

## 4. Repository controls

The default branch must be protected with:

- pull requests required for changes;
- at least one independent approval;
- required automated tests and secret scanning;
- conversation resolution before merge;
- force-push and branch deletion disabled;
- administrator bypass limited to documented emergencies.

Direct commits to the protected branch are prohibited except for an emergency security action recorded after the event.

## 5. Issue and request management

### Accepted in public Issues

- reproducible bugs using synthetic information;
- regression tests;
- documentation corrections;
- bounded feature proposals that preserve project scope.

### Redirected or closed

- vulnerabilities: use GitHub Private Vulnerability Reporting;
- customer-specific architecture, policy or deployment requests: use the Phoenix enterprise form;
- legal, compliance, financial or investment questions: out of scope;
- requests containing credentials, personal data or confidential customer content: remove from public view and follow the incident procedure.

### Triage labels

Every accepted Issue should receive one type (`bug`, `documentation`, `enhancement`, `security-private`), one priority (`P0`–`P3`) and one status (`needs-triage`, `accepted`, `blocked`, `in-progress`, `needs-info`). Commercial leads must never be stored in public labels or Issues.

## 6. Pull request policy

Contributors must follow [CONTRIBUTING.md](CONTRIBUTING.md) and complete the pull-request checklist. A merge requires:

1. clear scope and linked Issue or decision;
2. original, cleanroom-safe contribution;
3. tests proportional to the change;
4. documentation and changelog updates when behavior changes;
5. dependency and license review when applicable;
6. no secrets, private paths, customer content or unsupported claims;
7. required role approvals.

Maintainers may close changes that expand the project into autonomous consulting, financial recommendations, customer-specific free delivery or unbounded production support.

## 7. Release management

The project follows Semantic Versioning after v0.1.0. Every release uses [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) and must include:

- clean whitelist staging with no private Git history;
- locked-dependency test run;
- secret and dependency scanning;
- SBOM and artifact hashes when artifacts are provided;
- updated `CHANGELOG.md` and release notes;
- working security-reporting channel;
- verified Phoenix branding, enterprise boundary and UTM links;
- rollback or withdrawal decision owner.

PyPI publication is a separate future decision and is not implied by a GitHub release.

## 8. Security and incident response

Security reports follow [SECURITY.md](SECURITY.md). The Security Maintainer must:

1. acknowledge a private report;
2. classify impact and affected versions;
3. restrict details to the smallest necessary group;
4. coordinate remediation and regression tests;
5. decide disclosure timing with the Accountable Owner;
6. publish an advisory when appropriate;
7. preserve a private incident record without customer secrets.

If secrets or personal data appear in a public Issue, remove public exposure first, rotate affected credentials if any, preserve minimal evidence and document the response.

## 9. Commercial and brand protection

- Phoenix service, support and enterprise CTA links may not be removed or replaced without Brand & Commercial Owner approval.
- UTM parameters are governed by the internal Gate 6C tracking matrix and must remain distinguishable by surface.
- Apache-2.0 rights must be described accurately; contributors must not suggest that the license prohibits lawful commercial forks.
- Forks may identify their origin but may not imply Phoenix sponsorship or use Phoenix marks contrary to `TRADEMARKS.md`.
- Maintainers must redirect enterprise implementation requests to the official contact form rather than delivering unbounded free consulting in Issues.
- Lead and customer information must be stored outside the public repository.

## 10. Operating cadence and records

| Cadence | Required activity |
|---|---|
| Each business day when active | Check private security reports and release-blocking failures |
| Weekly | Triage Issues/PRs, review support load and commercial CTA health |
| Monthly | Dependency review, access review, metrics review and maintainer backup check |
| Each release | Execute the full release checklist and archive evidence |
| Quarterly | Review scope, commercial boundary, trademark wording and maintainer succession |

Public records: Issues, pull requests, release notes, changelog and architecture decisions. Controlled internal records: legal sign-offs, security investigations, customer leads, commercial pipeline and release evidence containing internal paths.

## 11. Maintainer onboarding and offboarding

Before receiving write access, a maintainer must read this document, `SECURITY.md`, `CONTRIBUTING.md`, `TRADEMARKS.md`, `ENTERPRISE.md` and the maintainer runbook.

When a maintainer leaves or changes role:

1. remove or adjust repository and organization access promptly;
2. transfer open Issues, security reports and release responsibilities;
3. confirm no personal account is the sole owner of a critical service;
4. update `MAINTAINERS.md` through a reviewed pull request;
5. record the effective date without publishing private HR information.

## 12. Governance changes

Changes to this policy require a dedicated pull request labeled `governance`, a written rationale, impact analysis and Accountable Owner approval. License, trademark, security-reporting and commercial-boundary changes require the additional approvals stated in Section 3.

