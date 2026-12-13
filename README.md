<div align="center">

# ⚡ git-oops v1.3.0 (The Final Edition)

### *The Zero-Step Autonomous AI Agent Safety Harness & Terminal Crash Interceptor.*
**Human Mode: Roasted by a Staff Engineer │ Agent Mode: The Headless Shield for Coding Agents**

![git-oops Hero Banner](https://raw.githubusercontent.com/Hao610/git-oops/main/assets/readme-hero.jpg)

[![CI Suite](https://github.com/Hao610/git-oops/actions/workflows/ci.yml/badge.svg)](https://github.com/Hao610/git-oops/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/Release-v1.3.0%20The%20Final%20Edition-blue.svg)](https://github.com/Hao610/git-oops/releases)
[![Auto-Updater](https://img.shields.io/badge/Auto--Updater-Autonomous%20Zero--Touch-blue)](https://github.com/Hao610/git-oops)
[![PyPI](https://img.shields.io/badge/pypi-v1.3.0-blue.svg)](https://pypi.org/project/git-oops/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/Hao610/git-oops/blob/main/LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue?logo=python)](https://www.python.org/)
[![Zero-Step-Hooks](https://img.shields.io/badge/Git%20Hooks-Zero--Step%20Global-success)](https://github.com/Hao610/git-oops)
[![L8-Full-Defense](https://img.shields.io/badge/L8%20Defense-Full%20Spectrum%20Armor-green)](https://github.com/Hao610/git-oops)
[![MCP-Ready](https://img.shields.io/badge/MCP-Native%20Server%20Ready-purple)](https://github.com/Hao610/git-oops)
[![Spend-Protection](https://img.shields.io/badge/Wallet-Circuit%20Breaker%20Protected-orange)](https://github.com/Hao610/git-oops)

</div>

---

## 😤 Why git-oops?

### For Humans:
Your script crashes with a 50-line traceback. You're exhausted, and ChatGPT gives you a polite 6-paragraph email instead of a 2-line fix.
`git-oops` roasts your sloppy code with razor-sharp wit and applies a surgical 1-click git patch directly in your terminal.

### For Autonomous AI Coding Agents (Antigravity, Claude, Cursor, Windsurf, Qoder, Codex, Devin):
Modern autonomous coding agents face catastrophic failure modes:
1. **Context Bloat**: Multi-thousand line terminal dumps overflow agent context windows.
2. **Infinite Thrashing**: Agents get trapped in loops editing and reverting the same code.
3. **Ghost Hallucinations**: Agents import non-existent libraries or fall into typosquatted package traps.
4. **Blast-Radius Disasters**: Agents accidentally execute `rm -rf` or destructive force-pushes.
5. **Code Degradation & Slop**: Agents inflate cyclomatic complexity or cheat failing tests by deleting assertions.

**`git-oops` provides the missing runtime safety harness that shields your repository, your sanity, and your wallet.**

---

## 🏛️ The Eight Pillars of AI Agent Defense (L1 - L8 Architecture)

`git-oops` implements the world's first unified, air-gapped 8-layer defense continuum designed to prevent autonomous coding agents from destroying, degrading, or corrupting software repositories:

| Layer | Defense Pillar | Core Engine | Scope & Safeguard |
| :---: | :--- | :--- | :--- |
| **L8** | **The Human Operator** | `src/cli.py` | Anti-gaslighting alerts, 1ms deterministic solver, and sanity confirmation. |
| **L7** | **Sovereignty & Air-Gap** | `src/hardware.py` | 100% offline LLM routing, OOB containment, and hardware kill switches. |
| **L6** | **Cognitive Alignment** | `src/consensus.py` | Semantic intent-diff invariant gating and multi-agent anti-collusion mutex. |
| **L5** | **Supply Chain Armor** | `src/supply_chain.py` | Phantom dependency interception, typosquatting guard, and secret masking. |
| **L4** | **Anti-Slop Engine** | `src/sentinel.py` | AST cyclomatic complexity limits and test-deletion fraud prevention. |
| **L3** | **Audit & Pre-Flight** | `src/blackbox.py` | Zero-telemetry blackbox recorder, Obsidian Web HUD, and reflog autopsy. |
| **L2** | **Execution Firewall** | `src/firewall.py` | `shlex` lexical decomposition against shell hijacking (`curl \| bash`). |
| **L1** | **Safety Guard** | `src/firewall.py` | Destructive command prevention (`git reset --hard`, destructive aliases). |

---

## 🌟 The 30 Super-Capabilities

| # | Capability | Module | What It Does | Why It Matters |
| :-: | :--- | :--- | :--- | :--- |
| **1** | 🧑‍💻 **Dual-Mode Engine** | `src/cli.py` | Human visual mode or `--agent` / `--json` headless mode. | Works equally well for human engineers and autonomous agents. |
| **2** | 🔌 **Native MCP Server** | `src/mcp_server.py` | Exposes tools over stdio (`git-oops --mcp`). | Attaches to Antigravity, Claude, Cursor, Windsurf, Qoder, and all MCP agents. |
| **3** | 🛑 **Anti-Thrashing Watchdog** | `src/watchdog.py` | Detects repeated edit-revert oscillations (> 3 times). | Halts runaway agent loops before burning through API credits. |
| **4** | 🛡️ **Blast-Radius Firewall** | `src/firewall.py` | Intercepts `rm -rf`, `force-push`, and wildcard deletions. | Prevents rogue agents from wiping out the filesystem or git history. |
| **5** | 🕵️ **Supply-Chain Shield** | `src/firewall.py` | Blocks hallucinated/typosquatted package installs. | Protects against AI package hallucination attacks. |
| **6** | 🚨 **Egress Sniffer Probe** | `src/sentinel.py` | Scans patches for unauthorized phone-home connections. | Blocks trojans and telemetry data exfiltration in patches. |
| **7** | 🔒 **Multi-Agent Mutex** | `src/watchdog.py` | Cooperative file lease locks across multiple agent workers. | Stops concurrent agents from overwriting each other's changes. |
| **8** | 🪞 **Shadow Workspace** | `src/shadow.py` | Verifies patches inside an ephemeral clone directory. | The real file is changed only by the normal confirmation flow or explicit `--yes`. |
| **9** | 👻 **Polyglot Ghost Linter** | `src/guardian.py` | 0 ms AST import check across 15+ major programming languages. | Blocks patches containing non-existent hallucinated packages. |
| **10** | 🧪 **Regression Guard** | `src/guardian.py` | Runs project tests in sandbox before modifying files. | Prevents agents from breaking existing verified features. |
| **11** | ⚖️ **Cross-Model Consensus** | `src/consensus.py` | Requires 2 independent models to agree on root causes. | Eliminates single-model hallucination single-points-of-failure. |
| **12** | ✂️ **Polyglot Anti-Slop** | `src/polyglot.py` | Multi-language cyclomatic complexity, nesting, and bypass cheat guards across 15+ languages. | Stops agents from writing unmaintainable spaghetti code or skipping tests. |
| **13** | 🔐 **Critical Invariant Guard** | `src/invariant.py` | Guards security-critical paths (`auth/`, `crypto/`) and `@oops:critical` annotations. | Intercepts silent auth bypasses and deleted raise/throw checks. |
| **14** | 🩺 **System Doctor Diagnostics** | `src/doctor.py` | Single-command health check for Python, Git, hooks, and local LLMs (`--doctor`). | Guarantees runtime readiness with zero setup friction. |
| **15** | 📜 **License Taint Shield** | `src/sentinel.py` | Blocks patches containing viral GPL/AGPL copy-paste headers. | Protects commercial codebases from open-source license lawsuits. |
| **16** | 📉 **Context Log Squeezer** | `src/squeezer.py` | Compresses 5,000-line stacks to 20 focused lines. | Saves 90% of token context window costs. |
| **17** | 🔒 **Secret Redactor** | `src/squeezer.py` | Automatically masks API keys and tokens (`<REDACTED_SECRET>`). | Prevents credential leakage across external LLM boundaries. |
| **18** | ✈️ **Flight Recorder** | `src/blackbox.py` | Logs every action, motivation, and takes file snapshots. | Full auditability of what your autonomous agent did overnight. |
| **19** | ⏪ **Time-Machine Rewind** | `src/blackbox.py` | `--rewind <step_id>` restores snapshot state. | 1-second recovery if an agent takes a wrong path. |
| **20** | 🔄 **Unified Quality Audit** | `src/quality_audit.py` | 6-dimension code quality audit gate (`--quality-audit`). | Blocks commits unless 100% of quality dimensions pass. |
| **21** | 🪝 **Zero-Step Global Hooks** | `src/hooks.py` | Universal machine-wide git interception via `core.hooksPath`. | Zero manual setup; protects every git repository on the machine. |
| **22** | ⚡ **Sub-Second Pre-Flight** | `src/hooks.py` | Replicates full CI/CD locally in <0.3s before commit/push. | Blocks secrets, SQLi, command injection, and slop instantly. |
| **23** | 📡 **Dynamic OTA Security Feed** | `src/rules.py` | Silent background auto-sync of latest CVEs & malicious package rules. | Rules update automatically whenever connected; zero code changes needed. |
| **24** | 🎛️ **Obsidian Glassmorphism HUD** | `src/hud.py` | Live web dashboard (`git-oops --hud`) with dark frosted glass design. | Real-time monitoring of spend, locks, hardware telemetry, and panic salvage. |
| **25** | ⚡ **1ms Deterministic AST Solver** | `src/solver.py` | Zero-AI / Zero-LLM symbolic compiler deductions for fatal errors. | Fixes NoneType, KeyError, and ZeroDivision in 1ms with 0 tokens and $0.00 cost. |
| **26** | 🦙 **Pure-Offline Local LLM** | `src/local_llm.py` | Sub-second native connector for Ollama & vLLM (`--local`). | 100% private and air-gapped bug fixing without internet or cloud APIs. |
| **27** | 🔍 **Supply-Chain Phishing Guard** | `src/supply_chain.py` | Levenshtein distance check + Google OSV live database audit. | Intercepts typosquatted dependency decoy attacks like `reqeusts` and `colorma`. |
| **28** | 🌡️ **Hardware Sentinel & Throttling** | `src/hardware.py` | Monitors battery (<15%) and thermal limits; pins agents to E-Cores. | Prevents rogue AI agent loops from frying your laptop or draining battery. |
| **29** | 🛡️ **Pre-PR Staff Gatekeeper** | `src/reviewer.py` | Pre-flight audit comparing branch changes against main (`--review-pr`). | Instant staff-level review of security, complexity drift, and test parity. |
| **30** | 🩹 **Reflog Autopsy & Crash Replay** | `src/salvage.py` | Rescues lost commits (`--salvage`) and replays variable snapshots (`--replay`). | 1-click disaster recovery even after destructive `git reset --hard` or fatal crashes. |

---

## ⚡ The Dual-Mode Architecture

```text
                        [ Terminal Crash / Agent Execution ]
                                          │
                   ┌──────────────────────┴──────────────────────┐
                   ▼                                             ▼
        [ 🧑‍💻 HUMAN MODE ]                                [ 🤖 AGENT MODE ]
  • High-Fidelity Rounded Cards                   • Clean Machine-Readable JSON
  • Caustic Critic Roasts (Staff/Chef)            • 90% Context Log Squeezer & Redactor
  • Interactive [y/N] Patch Confirmation          • Blast-Radius Firewall & AST Linter
  • Instant `--undo` Reversion                    • Anti-Thrashing Watchdog & Mutex
                   │                                             │
                   └──────────────────────┬──────────────────────┘
                                          ▼
                         [ 🛡️ SHA-256 Cache & Circuit Breaker ]
                         [ 🔌 Native Model Context Protocol (MCP) ]
```

---

## 🚀 Beginner Quickstart (1-Minute Guide)

### 1. Install Globally:
```bash
pip install git-oops
```
> **Automatic global hooks**: `git-oops` configures machine-wide hooks in the background. Every `git commit` and `git push` across your repositories uses the configured pre-flight checks.

### 2. Live Obsidian Web HUD:
Launch the real-time glassmorphism dashboard in one command:
```bash
git-oops --hud
```

### 3. Connect to Any AI Tool (MCP or Subshell):

#### Option A: For Antigravity, Claude Desktop, Cursor, Windsurf, Qoder & All MCP Agents:
Add this to your MCP configuration:
```json
{
  "mcpServers": {
    "git-oops": {
      "command": "git-oops",
      "args": ["--mcp"]
    }
  }
}
```

#### Option B: For Any Subshell / CLI AI Agent (Codex, Devin, Copilot, Aider, Roo Code, Cline):
Simply tell your agent in prompt or rule:
> *"Always diagnose and apply patches safely via: `git-oops --agent --file <file> --error \"<error>\" --yes`"*
It outputs clean machine-readable JSON without ANSI codes.

### 4. Interactive Terminal Commands:
```bash
# Human mode (roasts you & shows visual diff)
git-oops --file broken.py --error "KeyError: 'user_id'"

# 1ms Zero-AI Symbolic AST repair ($0.00 cost)
git-oops --file broken.py --error "AttributeError: 'NoneType' object has no attribute 'x'" --solver --yes

# Run full security pre-flight manually (L1-L8 local gatekeeper)
git-oops --pre-commit

# Pre-PR Staff Gatekeeper audit
git-oops --review-pr

# Resurrect lost work after an agent wipeout
git-oops --salvage

# Emergency Hardware Freeze & L6 Scope Limiter (v1.3.0)
git-oops --freeze
git-oops --unfreeze
git-oops --scope "auth,models" --max-files 4
git-oops --verify-gate src/app.py
```

---

## 🧪 Comprehensive Test Suite

Run the full test suite before release:

```bash
pytest tests -v
```

The test suite is maintained alongside the codebase. Run it locally before release and treat its current result as the source of truth.

---

## 🔒 Privacy-First, with Transparent Update Traffic

We believe developer tools should never spy on you or your AI agents:
- **No usage telemetry**: The project does not send user analytics, source files, or audit logs to a central service.
- **Automatic updates**: When network access is available, the updater checks PyPI for newer releases and the rules engine may fetch security-rule updates. These requests are version/rule checks, not telemetry.
- **Local safety checks**: Firewalls, anti-thrashing heuristics, AST parsing, and secret redactors run locally on your machine.
- **Data sovereignty**: The blackbox flight recorder, antibody memory DB, and shadow sandboxes are stored locally under `~/.git_oops/`, or under `GIT_OOPS_HOME` when that environment variable is set.
- **Credential Masking**: High-entropy strings, tokens, and keys are automatically sanitized before reaching any AI model.

---

## 🤝 Documentation & Community

- Check out the [Help & Beginner's Manual](https://github.com/Hao610/git-oops/blob/main/HELP.md) for full MCP step-by-step screenshots and command references.
- Review our [Legal Terms & Disclaimer](https://github.com/Hao610/git-oops/blob/main/LEGAL.md) for licensing, privacy, and autonomous agent safety notices.
- Read our [Accessibility Statement](https://github.com/Hao610/git-oops/blob/main/ACCESSIBILITY.md) for CLI and Web HUD A11y standards.
- Read our [Contributing Guidelines](https://github.com/Hao610/git-oops/blob/main/CONTRIBUTING.md) to set up your environment.
- Review our [Code of Conduct](https://github.com/Hao610/git-oops/blob/main/CODE_OF_CONDUCT.md).
- To report security vulnerabilities privately, please review [SECURITY.md](https://github.com/Hao610/git-oops/blob/main/SECURITY.md).
