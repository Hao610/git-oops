# Changelog

All notable changes to **`git-oops`** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.3.1] - 2026-12-13 — *The Final Edition*

### Added
- **Polyglot L4 Anti-Slop Engine (`polyglot.py`)**:
  - Full-spectrum complexity, nesting depth, and function length checks across 15+ languages: Python, JavaScript, TypeScript, JSX/TSX, PHP, Ruby, Java, Kotlin, C, C++, C#, Go, Rust, and Swift.
  - Language-specific cheat and bypass pattern interceptors: `as any`, `@ts-ignore`, `@Ignore`, `@Disabled`, empty `catch (Exception e) {}`, `_ = err`, and bare `except: pass`.
- **L6 Critical Invariant Guard (`invariant.py`)**:
  - Automatically protects security-critical paths (`auth/`, `payment/`, `crypto/`, `permission/`) and annotations (`# @oops:critical`, `// @oops:critical`).
  - Flags early return shortcuts (`return True` in auth functions) and deleted `raise/throw` checks.
- **Interactive Approval Queue in Web HUD (`approval_queue.py`, `hud.py`)**:
  - Non-TTY gated actions (`git push`, critical invariants) enter `PENDING_APPROVAL` and render live Approve / Reject / Emergency Freeze controls in the Obsidian Web HUD.
- **Native MCP Guardrail Tools (`mcp_server.py`)**:
  - Exposed `oops_preflight` and `oops_verify_gate` over JSON-RPC 2.0 so AI agents can self-audit before committing.
- **Graceful Fail-Safe & Auto-Update Controls (`hooks.py`, `updater.py`, `cli.py`)**:
  - Added `GIT_OOPS_BYPASS=1` emergency hook bypass (logged to local Blackbox audit trail) and `--disable-auto-update` / `--enable-auto-update` toggles.
- **Smart Incremental Test Gate (`incremental_test.py`)**:
  - Automatically maps staged source changes to matching test suites and executes incremental dry-runs with timeout protection before commit.
- **Project-Level Governance Policy (`policy.py`)**:
  - Introduced `.oops.toml` for repository-wide configuration of McCabe complexity limits, custom forbidden calls, and test commands (`git-oops --init-policy`).
- **Unified Code Quality Audit Gate (`quality_audit.py`)**:
  - Single-command 6-dimension code auditor via `git-oops --quality-audit`.
  - Audits polyglot complexity, dead imports, zombie scratch files, bare exceptions, AST CWE security, test integrity, and version consistency.
- **PR & Compliance Report Export (`report_export.py`)**:
  - Generates ready-to-paste GitHub PR Markdown scorecards or machine-readable JSON via `git-oops --export-report`.
- **One-Command Health Diagnostics (`doctor.py`)**:
  - Full system health check verifying Python/Git versions, global hook bindings, state directory permissions, and local LLM connectivity via `git-oops --doctor`.
- **Symmetric Clean Uninstall (`uninstall.py`)**:
  - `git-oops --uninstall-hooks` restores previous `core.hooksPath` and cleans generated hook shims safely.
- **PR Truth Auditor CI/CD Workflow (`pr-truth-auditor.yml`)**:
  - Air-gapped auditor isolation running from base branch to evaluate incoming PR diffs.
  - Automatically detects and closes PRs attempting direct modifications to CI/CD workflows, build configs, or core security files without an approved GitHub Issue.
- **Weekly CVE & Health Watchdog (`weekly-watchdog.yml`)**:
  - Automated weekly cron job running full regression tests and Google OSV dependency vulnerability checks.

### Changed
- Bumped project version to `1.3.1` across `pyproject.toml`, `git_oops/__init__.py`, and `src/__init__.py`.
- Updated `CONTRIBUTING.md` and `SECURITY.md` to document the mandatory Issue-first policy for CI/CD and core security changes.
- Refactored internal helper routines to guarantee McCabe cyclomatic complexity $\le 12$ and nesting depth $\le 4$ across all 24 Python modules.

---

## [1.2.1] - 2026-11-28 — *The Eight Pillars Edition*

### Added
- Zero-Step machine-wide git hooks auto-bootstrap on import.
- Hardware physical TTY gate (`CONIN$` / `/dev/tty`) for `git push`.
- Dynamic OTA security rules loader with background updates.
- Reflog Autopsy and Blackbox flight recorder integration.

---

## [1.2.0] - 2026-11-21 — *The Sovereign AI Governance Edition*

### Added
- Anti-Thrashing watchdog and multi-agent mutex lockfile.
- Release velocity circuit breaker.
- Initial AST CodeQL security scanner.

---

## [1.1.2] - 2026-11-21

### Added
- Cross-model arbitration consensus mechanism.
- Local LLM support for Ollama and vLLM.

---

## [1.0.5] - 2026-11-14

### Added
- Model Context Protocol (MCP) server integration (`--mcp`).
- Obsidian glassmorphism Web HUD interface (`--hud`).

---

## [0.1.0] - 2026-11-09

### Added
- Initial release: terminal crash analysis, surgical patch synthesis, and daily spend circuit breaker.
