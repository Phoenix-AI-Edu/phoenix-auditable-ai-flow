# GitHub Release Checklist

This checklist must be completed before the clean release repository is made public on GitHub. PyPI publication is explicitly deferred and is not part of v0.1.0.

## 1. Governance & Approval (Gate 5 Sign-off)
- [ ] Archived legal sign-off evidence has been re-verified against the exact public staging contents.
- [ ] Approved `TRADEMARKS.md`, `LICENSE`, `NOTICE`, and third-party notices match the staging contents.
- [ ] Owner has approved Phoenix branding, enterprise boundary, CTA links, and v0.1.0 Release copy.

## 2. Engineering Sign-off
- [ ] Engineering lead has reviewed `ENGINEERING_DISCLOSURE_REVIEW.md` and signed off on zero private asset leakage.
- [ ] Verified that all 59 tests pass in a clean virtual environment using the locked dependencies.

## 2A. Maintainer Governance

- [ ] Accountable Owner, Lead Maintainer, Release Manager, Security Maintainer, Brand & Commercial Owner, Community Moderator and backups are assigned in `MAINTAINERS.md`.
- [ ] Assigned maintainers have reviewed `GOVERNANCE.md` and `docs/MAINTAINER_RUNBOOK.md`.
- [ ] Default-branch protection, required reviews and required checks match `GOVERNANCE.md`.
- [ ] `CODEOWNERS`, CI and Dependabot configurations have been parsed and are active in GitHub.
- [ ] At least two authorized people can recover or administer the repository, or the Owner has recorded temporary single-maintainer risk acceptance.

## 3. Publication Pre-flight
- [ ] GitHub repository is created from clean whitelist staging with no private Git history.
- [ ] Repository description, topics, social preview, website link, and v0.1.0 Release copy carry Phoenix branding.
- [ ] **Security Channel Verified:** GitHub Private Vulnerability Reporting is enabled and its private-report link works.
- [ ] README, Release, Support, Enterprise, Issues, and Trademark CTA links retain their approved UTM parameters.
- [ ] Public clone smoke test, locked-dependency test run, secret scan, and release-manifest hash verification pass.
- [ ] Version tag `v0.1.0` created.

## 4. Deferred

- [ ] PyPI packaging and publication will be evaluated in a later, separately approved gate.
