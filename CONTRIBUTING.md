# Contributing to git-oops

We love your input! We want to make contributing to `git-oops` as easy and transparent as possible, whether it's:

- Reporting a bug
- Discussing the current state of the code
- Submitting a fix
- Proposing new features (e.g. adding new LLM providers, smarter diff algorithms)

---

## 🛠️ Development Setup

1. Fork the repo and create your branch from `main`:
   ```bash
   git checkout -b feature/my-cool-feature
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Or `.\venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```

3. Run the automated test suite before opening a PR:
   ```bash
   pytest tests -v
   ```
   *All tests must pass!*

---

## 📜 Pull Request Guidelines

1. **Keep it focused**: One bug fix or one feature per PR.
2. **Include unit tests**: If you add new logic (e.g. a new circuit breaker rule or CLI flag), please add corresponding tests in `tests/`.
3. **Preserve zero-dependency philosophy**: Keep dependencies lean. Avoid heavy external libraries unless strictly necessary.
4. **Pass all CI checks**: GitHub Actions will automatically run the pytest suite on every PR.
5. **Quality Audit Requirement**: Ensure `python -m git_oops --quality-audit` passes with 0 critical or high violations before submitting.

---

## 🔐 Mandatory Policy: CI/CD & Core Security Changes Require an Issue First

> **Important**: Direct Pull Requests modifying CI/CD pipelines or core security defense files are **automatically rejected and closed** by our PR Truth Auditor bot.

The following files and paths are classified as **Security-Sensitive Infrastructure**:
- `.github/workflows/` (all workflow YAML definitions)
- `pyproject.toml` and `setup.py` (build and dependency specifications)
- `tests/conftest.py` (test fixtures and harness configuration)
- Core safety and security modules: `git_oops/firewall.py`, `git_oops/hooks.py`, `git_oops/sentinel.py`, `git_oops/rules.py`, `git_oops/invariant.py`

### How to Propose Changes to Sensitive Files:
1. Open a **[GitHub Issue](https://github.com/Hao610/git-oops/issues/new/choose)** describing the proposed modification and its rationale.
2. Wait for maintainer review and sign-off.
3. Once approved, the maintainer will either guide the PR process or land the change directly.

Direct PRs that touch these sensitive files will be automatically marked with `SECURITY_SENSITIVE_FILES_MODIFIED` and closed without human intervention.

---

## 💬 Code of Conduct

Be welcoming, polite, and constructive. (Save the brutality strictly for the AI's code roasting feature! 😄)
