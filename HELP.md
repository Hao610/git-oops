# 🆘 Git-Oops Complete Manual: Beginner to Agent Master

Welcome to the definitive manual for **`git-oops`** — the Dual-Mode Terminal Crash Fixer and Autonomous AI Agent Safety Harness.

---

## 🐣 Absolute Beginner Quickstart (Zero-Confusion Guide)

If you are a complete beginner or don't know how to install CLIs and MCP servers, **follow these 3 simple steps**:

### Step 1: Install `git-oops` with 1 command
Open your terminal (PowerShell, Command Prompt, or Mac/Linux Terminal) and run:

```bash
git clone https://github.com/Hao610/git-oops.git
cd git-oops
pip install -e .
```
*(That's it! `git-oops` is now a global command on your computer.)*

---

### Step 2: Use it as a Human (Fix a broken file)
Whenever a script crashes:
```bash
git-oops --file broken.py --error "KeyError: 'user_id'"
```
- It roasts your code with funny commentary.
- It displays a high-fidelity visual card with a unified Git patch.
- Press **`y`** to apply the fix immediately to your file!
- Regret it? Type **`git-oops --undo broken.py`** to instantly restore your backup!

---

### Step 3: How to connect `git-oops` to Any AI Agent (Claude, Cursor, Antigravity, Qoder, Windsurf, etc.)

You don't need any networking knowledge. Modern AI assistants support **MCP (Model Context Protocol)**. Here is how to hook it up in 30 seconds:

#### For Claude Desktop:
1. Open Claude Desktop Settings ➔ **Developer** ➔ **Edit Config**.
2. Open your `claude_desktop_config.json` and paste this block:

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
3. Restart Claude Desktop. You will see a small hammer icon 🛠️ showing `git_oops_diagnose` and `git_oops_safe_exec`! Claude can now use your terminal tools safely!

#### For Antigravity (Google AGY):
In your workspace or global config, add to your MCP server configuration:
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
Now Antigravity subagents and autonomous tasks will automatically route code fixes and terminal commands through `git-oops`'s safety harness.

#### For OpenAI Codex / Qoder / Copilot CLI / Aider / Devin:
These tools execute shell commands in a sub-process. You don't even need to configure MCP!
Simply instruct the agent or set its system prompt / rule to:
> *"Whenever you encounter a crash or want to apply a patch safely, execute: `git-oops --agent --file <path> --error \"<error>\" --yes`"*

The agent will receive a pristine, single-turn JSON payload:
```json
{
  "status": "APPLIED",
  "target_file": "app.py",
  "step_id": 1731174000,
  "roast": "...",
  "root_cause": "KeyError on missing dict key",
  "cost_usd": 0.00012
}
```
Zero ANSI garbage, 100% reliable programmatic parsing across any autonomous agent!

---

## ⚡ Comprehensive Command Sheet

### 🧑‍💻 Human Mode (Interactive & Colorful)
| Task | Command | Description |
| :--- | :--- | :--- |
| **Check version** | `git-oops -v` / `--version` | Displays installed version string. |
| **Fix crash directly** | `git-oops -f app.py -e "..."` | Analyzes crash, roasts code, displays Git diff. |
| **Run command & intercept crash**| `git-oops -r "python app.py"` | Executes command live, catches crash, and auto-fixes. |
| **Undo last patch** | `git-oops -u app.py` | Restores the file from its `.oops.bak` snapshot. |
| **Check today's budget** | `git-oops -s` / `--status` | Shows today's spend down to 5 decimals. |
| **Set daily spend budget** | `git-oops --set-budget 2.50` | Hard-caps API spending at $2.50 USD. |
| **Set roast persona** | `git-oops --set-personality chef` | Locks in `chef`, `staff`, `kernel`, or `passive_aggressive`. |

### 🤖 Autonomous Agent Mode (Headless JSON & MCP)
| Task | Command | Description |
| :--- | :--- | :--- |
| **Machine-Readable Mode** | `git-oops -a -f app.py -e "..." -y` | Emits pure JSON without ANSI colors for AI parsing (`-a` / `--agent`). |
| **Start MCP Server** | `git-oops -m` / `--mcp` | Listens on stdio (JSON-RPC 2.0) for Claude, Cursor, Antigravity, Qoder, etc. |
| **Shadow Sandbox Isolation** | `git-oops --shadow -f app.py -e "..."` | Verifies a patch in an isolated temporary clone; the real file still requires confirmation or `--yes`. |
| **Dual-Model Consensus** | `git-oops --consensus -f app.py -e "..."` | Dispatches to two models; only patches if both agree. |
| **View Flight Recorder** | `git-oops --flight-log` | Displays audit log of recent agent decisions. |
| **Rewind Step** | `git-oops --rewind <step_id>` | Restores file state back to a previous snapshot step. |

---

## 🛡️ The Complete 20-Pillar Defense Matrix

1. **Dual-Mode Engine**: Human visual UI or headless agent JSON.
2. **Native MCP Server**: JSON-RPC 2.0 stdio server for modern AI tools.
3. **Blast-Radius Firewall**: Blocks `rm -rf`, `force-push`, and disk wiping.
4. **Supply-Chain Shield**: Blocks hallucinated and typosquatted package traps (`reqeusts`).
5. **Egress Sniffer**: Blocks patches containing unauthorized phone-home or data exfiltration calls.
6. **Multi-Agent Mutex**: Cooperative file locks preventing concurrent agents from corrupting files.
7. **Shadow Workspace**: Ephemeral clone sandbox; commits back only upon full validation.
8. **Anti-Thrashing Watchdog**: Halts agent edit-revert loops (> 3 times).
9. **Regression Guard**: Runs project unit tests in sandbox before modifying source code.
10. **AST Ghost-Import Linter**: 0 ms syntax scan blocking hallucinated non-existent modules.
11. **Cross-Model Consensus**: Dual-model arbitration eliminating single-model hallucinations.
12. **Anti-Bloat Complexity Slasher**: Rejects patches that inflate cyclomatic complexity into spaghetti code.
13. **License Taint Shield**: Blocks viral GPL/AGPL copy-paste contamination.
14. **Context Log Squeezer**: Compresses 5,000-line stack traces to 20 focused lines.
15. **Secret Redactor**: Auto-masks API keys and tokens (`<REDACTED_SECRET>`).
16. **Intent Prefetch Engine**: Markov-chain prediction prefetching next-step responses.
17. **Flight Recorder**: Full audit logging of agent intentions, tools, and snapshots.
18. **Time-Machine Rewind**: 1-click snapshot restoration to any previous step.
19. **Antibody Immunity DB**: Persistent cross-session memory ledger of verified architecture patterns.
20. **Anti-Bit-Rot Evolution**: Auto-migrates schema and models to prevent code aging over decades.

---

## ❓ FAQ & Troubleshooting

### Q1: `git-oops : The term 'git-oops' is not recognized`
Run `pip install -e .` inside the repository directory, or run with `python -m src.cli` directly.

### Q2: I don't have an API key. Can I still use it?
Yes! `git-oops` includes a deterministic offline diagnostic critic. You can test all 20 safety features, UI cards, and diff applications completely offline without an internet connection or credit card.

### Q3: What is the privacy policy regarding my code and files?
`git-oops` does not send user analytics, source files, or audit logs to a central service. Its safety checks run locally, and audit data stays on local disk at `~/.git_oops/` (or `GIT_OOPS_HOME` when set).

When a network connection is available, the automatic updater checks PyPI for newer releases and the security-rules updater may contact its documented update sources. Those version and rule checks are not usage telemetry.
- Secret redaction automatically masks all API keys and bearer credentials before any prompt reaches an LLM.

### Q4: What happens if an AI Agent proposes a bad patch that breaks my code?
You have two immediate safety nets:
1. **Interactive Prompt**: In human mode, `git-oops` asks `[y/N]` before applying any patch.
2. **Instant 1-Second Undo**: If a patch was applied, run `git-oops --undo <filepath>` to instantly revert to the pre-patch backup snapshot.
3. **Flight Rewind**: In autonomous agent mode, run `git-oops --rewind <step_id>` to restore any past snapshot.

### Q5: How do I change my daily API spending budget?
You can temporarily adjust it with the `--budget` flag:
```bash
git-oops --file app.py --error "..." --budget 2.50
```
Or permanently save your budget limit so it applies to all future runs:
```bash
git-oops --set-budget 3.00
```

### Q6: How does the Anti-Thrashing Watchdog distinguish normal edits from infinite loops?
`git-oops` calculates the SHA-256 cryptographic digest of every patch proposed per file. If an agent proposes the exact same patch or an immediate reverse toggle 3 times in a row, `git-oops` halts execution with `ANTI_THRASHING_HALT` to break the rabbit hole.

### Q7: Can I use `git-oops` with other programming languages?
Yes! 100% of all 20 defense modules are universally polyglot across **every single programming language and runtime ecosystem**:
- **Python (`.py`)**: Native AST syntax tree traversal & runtime module spec lookup.
- **JavaScript & TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`, `.mjs`)**: Validates ES6 imports & CommonJS `require()` against Node.js built-ins, `package.json`, and `node_modules`.
- **Go (`.go`)**: Validates package paths against standard library prefixes and `go.mod`.
- **Rust (`.rs`)**: Validates crate `use` statements against standard crates (`std`, `core`, `alloc`) and `Cargo.toml`.
- **Java & Kotlin (`.java`, `.kt`)**: Validates package imports against standard Java/Kotlin platform prefixes and build manifests.
- **C & C++ (`.c`, `.cpp`, `.cc`, `.h`, `.hpp`)**: Validates `#include` headers against standard C/C++ STL headers.
- **PHP (`.php`)**: Validates `use` / `require` against PHP core extensions, built-in classes (`PDO`, `DateTime`), and `composer.json`.
- **Ruby (`.rb`)**: Validates `require` against Ruby standard library modules and `Gemfile`.
- **.NET Ecosystem (C#, F#, VB.NET - `.cs`, `.fs`, `.vb`)**: Validates `using`, `open`, `Imports` directives against .NET standard base class library namespaces (`System`, `Microsoft`, `Windows`, `FSharp`) and project references (`.csproj`, `.fsproj`, `.vbproj`, `.sln`).
- **Swift (`.swift`)**: Validates `import` against Apple SDK & Swift stdlib (`Foundation`, `SwiftUI`, `Combine`, etc.) and `Package.swift`.
- **Dart & Flutter (`.dart`)**: Validates `import` against core Dart SDK (`dart:*`), Flutter SDK (`package:flutter/*`), and `pubspec.yaml`.
- **Scala (`.scala`, `.sc`)**: Validates `import` against Scala/Java stdlib and `build.sbt` / `pom.xml`.
- **Elixir (`.ex`, `.exs`)**: Validates `alias`, `import`, `require`, `use` against Elixir standard modules and `mix.exs`.
- **R (`.r`, `.R`)**: Validates `library()` / `require()` against base R packages and `DESCRIPTION`.
- **Julia (`.jl`)**: Validates `using` / `import` against Julia standard libraries and `Project.toml`.
- **Perl (`.pl`, `.pm`)**: Validates `use` / `require` against Perl core modules and `cpanfile`.
- **Haskell (`.hs`, `.lhs`)**: Validates `import` against base Prelude/Data/Control packages and `.cabal` / `stack.yaml`.
- **Zig (`.zig`)**: Validates `@import()` against builtin modules, local files, and `build.zig`.
- **Nim (`.nim`)**: Validates `import` against Nim standard library modules and `.nimble`.
- **Lua (`.lua`)**: Validates `require` against Lua standard libraries (`string`, `table`, `math`, `io`, etc.) and local module files.
- **Shell / Bash (`.sh`, `.bash`, `.zsh`)**: Validates `source` and `.` file targets against existing filesystem paths.
- **Other Languages & Exotic Scripts (`.clj`, `.erl`, `.d`, `.f90`, etc.)**: Universal fallback heuristic scanner automatically detects and blocks hallucinated/uninstalled modules.
All other modules (Blast-Radius Firewall, Log Squeezer, Secret Redactor, Watchdog, Mutex, Shadow Sandbox, and Native MCP Server) operate completely language-agnostic across any codebase!

### Q8: Where are local configurations and cache files stored?
All files are housed strictly inside your operating system's local user home directory:
- Configuration: `~/.git_oops/config.json`
- Spend Ledger: `~/.git_oops/spend_ledger.json`
- Deterministic Cache: `~/.git_oops/cache.json`
- Blackbox Flight Events: `~/.git_oops/memory/flight_recorder.jsonl`
- Antibody DB: `~/.git_oops/memory/antibodies.json`

### Q9: Does `git-oops` require internet access?
The core harness (firewall, squeezer, watchdog, linter, sandbox, and local cache) works without an internet connection. When online, git-oops automatically checks PyPI for package updates and may refresh security rules; optional cloud LLM integrations also require network access.

### Q10: How do I run `git-oops` in CI/CD pipelines (GitHub Actions, GitLab CI)?
Pass the `--agent` (or `--json`) flag along with `--yes` to auto-apply validated fixes without prompting:
```bash
git-oops --agent --file src/main.py --error "$ERROR_LOG" --yes
```
It returns standard Unix exit codes (`0` for success, non-zero for blocked/failures) with clean JSON for CI loggers.

### Q11: What makes git-oops different from standard linters or pre-commit hooks?
Standard linters check formatting and known syntax errors on static code, but they:
1. Don't catch runtime crash tracebacks or hallucinated package installations (`pip install reqeusts`).
2. Don't compress gigantic 5,000-line logs to save 90% of LLM context window costs.
3. Don't protect against infinite edit-revert loops when an agent gets stuck.
4. Don't provide an isolated shadow workspace or multi-agent concurrency mutex locks.
`git-oops` is an active **runtime safety harness and autonomous supervisor** specifically built for the era of AI coding agents.

### Q13: What new features and flags are available in v1.3.0 (The Final Edition)?
v1.3.0 introduces the complete Polyglot L4 Anti-Slop suite, L6 Critical Invariant Guard, unified pre-commit quality gate, PR Truth Auditor, and one-command system diagnostics:
- **`git-oops --quality-audit`**: Runs the 6-dimension Unified Code Quality Gate (Polyglot complexity, dead imports, zombie files, bare exceptions, AST security, test integrity).
- **`git-oops --doctor`**: Single-command diagnostics checking Python, Git, global hook bindings, state directory permissions, and local LLM connectivity.
- **`git-oops --export-report`**: Generates ready-to-paste PR Markdown scorecards or JSON compliance reports.
- **`git-oops --init-policy`**: Creates a default `.oops.toml` configuration template at repository root.
- **`git-oops --uninstall-hooks`**: Cleanly removes global git-oops hook shims and safely restores your previous `core.hooksPath`.
- **`git-oops --disable-auto-update` / `--enable-auto-update`**: Toggles background PyPI auto-update polling for air-gapped or pinned environments.
- **`GIT_OOPS_BYPASS=1`**: Emergency hook bypass environment variable (every bypass is recorded in the Blackbox audit trail).
- **`git-oops --hud`**: Launches the Obsidian Glassmorphism Web HUD (`http://localhost:8443`) for real-time telemetry (L8 full defense).
- **`git-oops --pre-commit`**: Executes the sub-second pre-flight checks (L1-L8 local gatekeeper).
- **`git-oops --pre-push`**: Verifies branch protection and checks outgoing commits before pushing.
- **`git-oops --solver`**: 1ms zero-AI symbolic deterministic crash solver ($0.00 cost, 0 tokens).
- **`git-oops --salvage`**: Git reflog autopsy to resurrect lost commits after an agent disaster.
- **`git-oops --replay`**: Post-mortem crash inspector reconstructing local scope variables.
- **`git-oops --review-pr`**: Pre-PR staff gatekeeper auditing changes against main.
- **`git-oops --hardware`**: Checks battery, thermal state, and process CPU throttling.
- **`git-oops --local`**: Routes repairs to local Ollama/vLLM for 100% offline air-gapped operation.
- **`git-oops --update-rules`**: Forces an immediate OTA sync of latest CVEs and security signatures.
- **`git-oops --freeze` / `--unfreeze` / `--kill-agents`**: Emergency Hardware Freeze lockfile and detached agent process sweep.
- **`git-oops --scope "<patterns>" --max-files N`**: Locks L6 blast-radius boundaries for autonomous tasks.
- **`git-oops --verify-gate <file>`**: Runs L4 Anti-Slop cyclomatic complexity and nesting depth gatekeeper.
- **`git-oops --check-velocity`**: Verifies release tag frequency against the version-churn circuit breaker.

### Q14: How can I add extra custom security rules or CI/CD checks after `pip install git-oops`?
`git-oops` implements an **Immutable Baseline + Additive Custom Policy** architecture:
- **Built-in Security Baseline is Permanent**: Core checks (SQL injection, command injection, arbitrary eval, secret token leaks, typosquatted package attacks) are hardcoded and non-deletable to guarantee repository integrity.
- **You Can Freely Add Custom Rules & Extra CI/CD**: You can seamlessly add your own team's private rules without modifying any code.

#### Option 1: Add Custom Rules Declaratively (`.oops-rules.json`)
Create a file named `.oops-rules.json` (or `.oops/rules.json`) in your repository root:
```json
{
  "extra_secret_patterns": [
    {
      "pattern": "CORP-[0-9]{8}-[A-Z]{4}",
      "label": "Internal Company Secret Token",
      "severity": "CRITICAL"
    }
  ],
  "extra_banned_packages": [
    "unapproved-internal-sdk",
    "deprecated-logging-lib"
  ],
  "extra_forbidden_calls": [
    "pickle.loads",
    "yaml.load"
  ]
}
```
Whenever anyone (human or AI agent) runs `git commit` or `git-oops --pre-commit`:
- Your custom secret patterns are automatically scanned.
- Any banned package listed in dependencies is blocked.
- Any invocation of forbidden functions (like `pickle.loads`) is halted by the AST static analyzer.

#### Option 2: Add Custom CI/CD Scripts (`.oops/check.py` or `.oops/check.sh`)
If your project needs custom linting (e.g. `ruff`, `black`), compilation checks, or proprietary tests on every commit:
1. Create a file `.oops/check.py` (or `.oops/check.sh`):
```python
# .oops/check.py
import sys
import subprocess

print("Running custom team format audit...")
res = subprocess.run(["ruff", "check", "."], capture_output=True)
if res.returncode != 0:
    print("Ruff lint failed!")
    sys.exit(1)
sys.exit(0)
```
2. When you `git commit`, `git-oops` runs its sub-second L3 security check first. If clean, it automatically executes your custom `.oops/check.py`. If your script exits with non-zero code, the commit is blocked!

#### Option 3: Global Machine-Wide Custom Rules (`~/.git_oops/rules/custom_rules.json`)
If you want your custom rules to apply to **every single Git repository** on your computer, put them in:
- `~/.git_oops/rules/custom_rules.json`
`git-oops` will automatically apply them globally.

---

### Q12: Can I customize the roasting style or turn it off entirely?
Yes! Use `--set-personality <type>` to switch between:
- `chef`: Sarcastic, high-standards restaurant kitchen head chef.
- `staff`: Pragmatic, deadpan L6 Staff Software Engineer.
- `kernel`: Grumpy, zero-nonsense systems developer.
- `passive_aggressive`: Polite but subtly biting critiques.
In `--agent` or `--json` mode, roasts are stripped or strictly contained within structured JSON fields so machine parsing remains untouched.
