# Security Policy

## Supported Versions

We release patches and security updates for the current active release line.

| Version | Supported          |
| ------- | ------------------ |
| 1.3.x   | :white_check_mark: |
| 1.1.x   | :white_check_mark: |
| 1.0.x   | :white_check_mark: |
| 0.2.x   | :white_check_mark: |
| 0.1.x   | :white_check_mark: |

---

## 🔒 Local Safety Controls & Data Sovereignty

`git-oops` keeps safety controls and local state on the developer's machine:
- **No usage telemetry**: No analytics, source-code uploads, audit-log uploads, or external usage tracking.
- **Local safety controls**: Firewalls, AST lexical decomposition, anti-slop complexity checks, secret redactors, and kill switches run locally. Automatic package and rule update checks are documented below.
- **L1-L8 Full-Spectrum Protection**:
  - **L1 (Safety Guard)**: Irreversible destructive command prevention (`git reset --hard`, destructive aliases).
  - **L2 (Execution Firewall)**: Shlex AST execution gating against shell hijacking (`curl | bash`).
  - **L3 (Audit & Pre-Flight)**: Air-gapped Blackbox flight recorder and Reflog Autopsy lifeboats.
  - **L4 (Anti-Slop Engine)**: Pre-commit cyclomatic complexity enforcement, polyglot slop interceptor, and test-deletion fraud prevention.
  - **L5 (Supply Chain Armor)**: Phantom dependency hallucination interception and high-entropy secret masking.
  - **L6 (Cognitive Alignment & Invariant Guard)**: Critical path invariant protection (`auth/`, `payment/`, `crypto/`, `@oops:critical`), semantic intent drift gating, and multi-agent anti-collusion mutex.
  - **L7 (Sovereignty & Air-Gap)**: Out-of-bounds network containment and hardware kill switches.
  - **L8 (The Human Operator)**: Panic protection, anti-gaslighting warnings, and operator sanity confirmation.
- **Local Storage Isolation**: Flight recorder logs, snapshots, and antibody databases reside locally under `~/.git_oops/`, or under `GIT_OOPS_HOME` when it is set.

---

## 🤖 Strict Bot-Enforced Policy for CI/CD & Core Security Files

To prevent automated agent poisoning or supply-chain compromise:
- **Direct PRs to Sensitive Files are Blocked**: Any Pull Request modifying `.github/workflows/`, `pyproject.toml`, `setup.py`, `tests/conftest.py`, or core security defense modules (`firewall.py`, `hooks.py`, `sentinel.py`, `rules.py`, `invariant.py`) will be **automatically flagged as `SECURITY_SENSITIVE_FILES_MODIFIED` and closed by the PR Truth Auditor bot**.
- **Required Procedure**: All changes affecting CI/CD pipelines, release configurations, dependencies, or core security rules **must be proposed via a GitHub Issue first** and explicitly approved by the maintainer before any PR is created.

---

## Reporting a Vulnerability

The `git-oops` team takes security, agent sandbox boundaries, and developer privacy seriously:

## Automatic Updates and Network Access

`git-oops` automatically checks PyPI for newer package releases when network access is available and may retrieve updated security rules from the documented rule sources. Update checks do not upload source code, audit logs, or usage analytics. Environments that require a strict air gap should block outbound network access or avoid invoking update-capable commands.
1. **API Key & Secret Exposure**: Ensuring secrets are never logged, cached in plain text, or emitted across session boundaries.
2. **Local Arbitrary Code Execution**: Ensuring patches applied by autonomous agents cannot execute malicious unverified payloads without explicit confirmation.
3. **Execution Firewall Integrity**: Ensuring syntax decomposition cannot be subverted by obscure subshell chaining or multi-stage eval expressions.

If you discover a security vulnerability within `git-oops`, please **do not open a public GitHub issue**. Instead, report it privately:

1. Open a **Private Security Advisory** on GitHub via the **Security** tab of this repository.
2. Provide a detailed summary of the vulnerability, including reproducible steps or proof-of-concept shell snippets.

### What to Expect:
- **Initial Response**: Within 24-48 hours acknowledging receipt of your report.
- **Triage & Patch**: A fix will be developed in a private branch and released promptly under `1.3.x`.
- **Credit**: You will be credited in the security advisory and release notes (unless you prefer anonymity).
