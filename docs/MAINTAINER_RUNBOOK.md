# Maintainer Runbook

This runbook turns [GOVERNANCE.md](../GOVERNANCE.md) into repeatable operating actions. It contains no production credentials, customer data or private legal evidence.

## 1. Start-of-duty checklist

1. Confirm your public role is recorded in `MAINTAINERS.md`.
2. Confirm multi-factor authentication is enabled on your GitHub account.
3. Verify that branch protection and required checks are active.
4. Verify access to private vulnerability reports appropriate to your role.
5. Read the current release notes, open P0/P1 Issues and pending security advisories.
6. Confirm the Phoenix enterprise contact link works without submitting a test lead unless authorized.

## 2. Weekly maintenance

### Issues

- Review `needs-triage` Issues.
- Remove public secrets or personal data immediately and escalate privately.
- Ask for a synthetic reproduction when information is insufficient.
- Route enterprise consulting requests to the official form.
- Close requests that conflict with project scope and explain the relevant policy.

### Pull requests

- Verify cleanroom/original-work declaration.
- Review scope, tests, documentation and changelog impact.
- Check dependency, license and supply-chain impact.
- Confirm no Phoenix trademark, CTA or enterprise-boundary change was hidden in a technical PR.
- Apply required reviewers defined by `GOVERNANCE.md`.

### Commercial health

- Confirm README, Release, Support, Enterprise and Issue contact links still work.
- Confirm UTM values remain present and distinct.
- Review aggregate CTA and lead metrics in the controlled internal scorecard.
- Never copy lead identities or form contents into public Issues.

## 3. Monthly maintenance

- Review direct and transitive dependencies for security and license changes.
- Run the locked test suite and secret scan.
- Review maintainer access and remove accounts that no longer need write permission.
- Confirm Private Vulnerability Reporting remains enabled.
- Review support hours, Issue volume and commercial conversions.
- Record any accepted residual risk and its Owner.

## 4. Issue priority guide

| Priority | Meaning | Initial response target |
|---|---|---:|
| P0 | Active secret exposure, severe vulnerability or release integrity failure | Immediate when observed |
| P1 | High-impact security or core workflow failure | One business day |
| P2 | Normal reproducible bug or important documentation failure | Five business days |
| P3 | Enhancement, question or low-impact cleanup | Next scheduled triage |

Targets are community operating goals, not contractual SLAs.

## 5. Release procedure

1. Freeze release scope and assign Release Manager.
2. Build a clean whitelist staging directory.
3. Re-verify legal, trademark and engineering sign-off against exact staging contents.
4. Run locked tests, secret scan, dependency audit and SBOM validation.
5. Review README claims, enterprise boundary and every UTM CTA.
6. Update changelog, version, release notes and hashes.
7. Obtain all approvals required by `GOVERNANCE.md`.
8. Publish GitHub tag and release; PyPI remains separate unless explicitly approved.
9. Clone the public repository into a clean directory and repeat smoke verification.
10. Record evidence and begin the 30-day observation scorecard.

## 6. Security report procedure

1. Keep the report private.
2. Acknowledge receipt without promising a fix date before triage.
3. Reproduce using synthetic information.
4. Assign severity and affected versions.
5. Prepare the smallest safe fix and regression test.
6. Coordinate release and advisory timing.
7. Rotate credentials immediately if exposure is possible.
8. After resolution, document lessons without publishing exploit-sensitive details prematurely.

## 7. Commercial inquiry procedure

Public maintainers may explain project scope but must not perform free customer-specific diagnostics in an Issue.

1. Identify whether the request is a bug or an enterprise engagement.
2. For enterprise work, share the official Phoenix contact link.
3. Do not quote unapproved prices, promise functionality or collect customer documents in GitHub.
4. Keep commercial follow-up in the controlled Phoenix pipeline.
5. Preserve the distinction between open-source support and separately contracted services.

## 8. Handover checklist

- [ ] Open security reports transferred to an authorized maintainer.
- [ ] Open release and P0/P1 work assigned.
- [ ] GitHub roles and recovery ownership verified.
- [ ] Commercial CTA ownership and measurement handoff confirmed.
- [ ] Internal evidence location communicated through a private channel.
- [ ] Departing access removed after handoff.
- [ ] `MAINTAINERS.md` updated without exposing private HR data.

## 9. Emergency stop conditions

Pause releases and notify the Accountable Owner when any of the following occurs:

- private source, credential, customer information or restricted data is found;
- a Critical/High vulnerability lacks an accepted disposition;
- license, trademark or legal approval cannot be verified;
- tests or clean staging cannot be reproduced;
- public messaging materially overstates production readiness or compliance;
- the commercial CTA is broken or routes leads to an uncontrolled destination;
- required maintainer authority is unavailable.

