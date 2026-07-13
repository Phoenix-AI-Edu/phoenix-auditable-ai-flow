# GitHub Release Checklist

This checklist must be completed before the clean release repository is made public on GitHub. PyPI publication is explicitly deferred and is not part of v0.1.0.

## 1. Governance & Approval (Gate 5 Sign-off)
- [x] Owner confirmed required human legal sign-offs are complete and authorized the exact v0.1.0 staging for GitHub publication.
- [x] Approved `TRADEMARKS.md`, `LICENSE`, `NOTICE`, and third-party notices match the staging contents.
- [x] Owner approved Phoenix branding, enterprise boundary, CTA links, and v0.1.0 Release copy.

## 2. Engineering Sign-off
- [x] Owner confirmed the required engineering human sign-off is complete; clean staging contains no identified private asset reference.
- [x] Verified that all 59 tests pass locally and in GitHub Actions using locked dependencies.

## 2A. Maintainer Governance

- [x] Bootstrap roles are assigned to `RINGCHEN`; Owner accepted temporary single-maintainer risk and required backup remediation within 30 days.
- [x] Bootstrap maintainer governance, commercial boundary and runbook were included in the reviewed staging.
- [ ] Default-branch protection, required reviews and required checks match `GOVERNANCE.md`.
- [ ] `CODEOWNERS`, CI and Dependabot configurations have been parsed and are active in GitHub.
- [x] Owner recorded temporary single-maintainer risk acceptance for v0.1.0; a second Organization administrator remains a 30-day remediation item.

## 3. Publication Pre-flight
- [ ] GitHub repository is created from clean whitelist staging with no private Git history.
- [ ] Repository description, topics, social preview, website link, and v0.1.0 Release copy carry Phoenix branding.
- [ ] **Security Channel Verified:** GitHub Private Vulnerability Reporting is enabled and its private-report link works.
- [ ] README, Release, Support, Enterprise, Issues, and Trademark CTA links retain their approved UTM parameters.
- [ ] Public clone smoke test, locked-dependency test run, secret scan, and release-manifest hash verification pass.
- [ ] Version tag `v0.1.0` created.

## 4. Deferred

- [ ] PyPI packaging and publication will be evaluated in a later, separately approved gate.
