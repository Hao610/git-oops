"""
Git-Oops v1.3.0 — Pillar 1: Polyglot L4 Anti-Slop Engine
Multi-language complexity, nesting, function-length, and cheat-bypass detection.
Zero heavy external dependencies: pure deterministic lexer/brace-depth + branch counter.
"""

import re
from typing import List, Dict, Any, Tuple, Optional

# ---------------------------------------------------------------------------
# Branch-counting keyword sets per language family
# ---------------------------------------------------------------------------

_BRANCH_KEYWORDS_C_LIKE = frozenset([
    "if", "else", "elif", "for", "while", "do", "switch", "case",
    "catch", "except", "finally", "try", "with", "assert",
])

_BRANCH_KEYWORDS_GO = frozenset([
    "if", "else", "for", "switch", "case", "select", "defer", "go",
])

_BRANCH_KEYWORDS_RUST = frozenset([
    "if", "else", "for", "while", "loop", "match", "if let", "while let",
])

_BRANCH_KEYWORDS_RUBY = frozenset([
    "if", "elsif", "else", "unless", "while", "until", "for", "begin",
    "rescue", "ensure", "case", "when",
])

# Map extension -> (branch_keywords, block_open, block_close)
_LANG_CONFIG: Dict[str, Tuple[frozenset, str, str]] = {
    ".py":   (_BRANCH_KEYWORDS_C_LIKE, ":", ""),
    ".js":   (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".jsx":  (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".ts":   (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".tsx":  (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".php":  (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".java": (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".c":    (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".h":    (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".cpp":  (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".hpp":  (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".cc":   (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".cs":   (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".go":   (_BRANCH_KEYWORDS_GO,    "{", "}"),
    ".rs":   (_BRANCH_KEYWORDS_RUST,  "{", "}"),
    ".kt":   (_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".swift":(_BRANCH_KEYWORDS_C_LIKE, "{", "}"),
    ".rb":   (_BRANCH_KEYWORDS_RUBY, "do", "end"),
}

# ---------------------------------------------------------------------------
# Language-specific cheat / slop guards
# ---------------------------------------------------------------------------

_CHEAT_PATTERNS: Dict[str, List[Tuple[re.Pattern, str]]] = {
    "python": [
        (re.compile(r"@pytest\.mark\.skip"),    "pytest.mark.skip detected — hidden test suppression"),
        (re.compile(r"@unittest\.skip"),        "unittest.skip detected — hidden test suppression"),
        (re.compile(r"except\s*:\s*(pass|\.\.\.)", re.MULTILINE), "bare except-pass / except-ellipsis — swallowed error"),
    ],
    "js_ts": [
        (re.compile(r"\bas any\b"),             "TypeScript 'as any' — type safety bypass"),
        (re.compile(r"@ts-ignore"),             "@ts-ignore — suppressed type error"),
        (re.compile(r"@ts-expect-error"),       "@ts-expect-error — suppressed type error"),
        (re.compile(r"//\s*eslint-disable"),    "eslint-disable comment detected"),
        (re.compile(r"\bit\.skip\b|\btest\.skip\b|\bdescribe\.skip\b"), "skipped test block detected"),
        (re.compile(r"\bxtest\b|\bxit\b|\bxdescribe\b"), "disabled test (xtest/xit/xdescribe) detected"),
    ],
    "java_kotlin": [
        (re.compile(r"@Ignore\b"),              "@Ignore — suppressed JUnit test"),
        (re.compile(r"@Disabled\b"),            "@Disabled — suppressed JUnit 5 test"),
        (re.compile(r"catch\s*\(\w+\s+\w+\)\s*\{\s*\}", re.DOTALL), "empty catch block — swallowed exception"),
        (re.compile(r'@SuppressWarnings\(\s*"all"\s*\)'),            "@SuppressWarnings(\"all\") — blanket suppression"),
    ],
    "c_cpp": [
        (re.compile(r"#pragma\s+warning\s*\(\s*disable"),  "#pragma warning(disable) — suppressed warning"),
        (re.compile(r"\bstrcpy\s*\("),                     "unsafe strcpy() — use strncpy/strlcpy"),
        (re.compile(r"\bgets\s*\("),                       "unsafe gets() — use fgets"),
        (re.compile(r"\bsprintf\s*\("),                    "unsafe sprintf() — use snprintf"),
    ],
    "go": [
        (re.compile(r"\b_\s*=\s*\w+\s*\.Err\(\)"),        "silently swallowed error: _ = *.Err()"),
        (re.compile(r"\b_\s*=\s*\w+"),                    "discarded error or value with _ assignment"),
    ],
    "rust": [
        (re.compile(r"#\[ignore\]"),                       "#[ignore] — suppressed Rust test"),
        (re.compile(r"\bunsafe\s*\{"),                     "unsafe block detected — review required"),
        (re.compile(r"\.unwrap\(\)"),                      ".unwrap() chain — may panic in production"),
    ],
}

_EXT_TO_CHEAT_FAMILY: Dict[str, str] = {
    ".py": "python",
    ".js": "js_ts", ".jsx": "js_ts", ".ts": "js_ts", ".tsx": "js_ts", ".php": "js_ts",
    ".java": "java_kotlin", ".kt": "java_kotlin",
    ".c": "c_cpp", ".h": "c_cpp", ".cpp": "c_cpp", ".hpp": "c_cpp", ".cc": "c_cpp",
    ".go": "go",
    ".rs": "rust",
}


def _strip_strings_and_comments(source: str, ext: str) -> str:
    """Remove string literals and line comments to avoid false positives in pattern matching."""
    if ext in (".py", ".rb"):
        source = re.sub(r'#[^\n]*', '', source)
        source = re.sub(r'""".*?"""', '""', source, flags=re.DOTALL)
        source = re.sub(r"'''.*?'''", "''", source, flags=re.DOTALL)
    elif ext in (".c", ".h", ".cpp", ".hpp", ".cc", ".java", ".cs", ".go", ".rs", ".kt", ".swift"):
        source = re.sub(r'//[^\n]*', '', source)
        source = re.sub(r'/\*.*?\*/', '', source, flags=re.DOTALL)
    elif ext in (".js", ".jsx", ".ts", ".tsx", ".php"):
        source = re.sub(r'//[^\n]*', '', source)
        source = re.sub(r'/\*.*?\*/', '', source, flags=re.DOTALL)
    return source


def _count_branches(source: str, branch_keywords: frozenset) -> int:
    """Count branch decision points via keyword tokenization (approximation for non-AST langs)."""
    complexity = 1
    token_re = re.compile(r'\b(\w+)\b')
    for m in token_re.finditer(source):
        if m.group(1) in branch_keywords:
            complexity += 1
    return complexity


def _measure_max_brace_depth(source: str) -> int:
    """Measures maximum brace nesting depth for C-like languages."""
    depth = 0
    max_depth = 0
    for ch in source:
        if ch == '{':
            depth += 1
            max_depth = max(max_depth, depth)
        elif ch == '}':
            depth = max(0, depth - 1)
    return max_depth


def _measure_max_indent_depth(source: str) -> int:
    """Measures maximum indentation depth (Python/Ruby indentation-based nesting)."""
    max_depth = 0
    for line in source.splitlines():
        stripped = line.lstrip()
        if not stripped:
            continue
        spaces = len(line) - len(stripped)
        depth = spaces // 4
        max_depth = max(max_depth, depth)
    return max_depth


def _find_py_functions(lines: List[str]) -> List[Tuple[str, int]]:
    func_re = re.compile(r'^(async\s+)?def\s+(\w+)\s*\(')
    starts = []
    for i, line in enumerate(lines):
        m = func_re.match(line.strip())
        if m:
            starts.append((m.group(2), i))
    return starts


def _find_c_like_functions(lines: List[str]) -> List[Tuple[str, int]]:
    func_re = re.compile(
        r'(?:(?:public|private|protected|static|async|fn|func|fun|def|void|int|string|bool|auto)\s+)*'
        r'(\w+)\s*\([^)]*\)\s*(?::\s*\w+\s*)?\{'
    )
    starts = []
    ignore_set = {"if", "for", "while", "switch", "catch", "else"}
    for i, line in enumerate(lines):
        m = func_re.search(line)
        if m and m.group(1) not in ignore_set:
            starts.append((m.group(1), i))
    return starts


def _find_rb_functions(lines: List[str]) -> List[Tuple[str, int]]:
    func_re = re.compile(r'^\s*def\s+(\w+)')
    starts = []
    for i, line in enumerate(lines):
        m = func_re.match(line)
        if m:
            starts.append((m.group(1), i))
    return starts


def _split_into_functions(source: str, ext: str) -> List[Tuple[str, int, int]]:
    """Split source into (name, start_line, end_line) function blocks."""
    lines = source.splitlines()
    if ext == ".py":
        starts = _find_py_functions(lines)
    elif ext == ".rb":
        starts = _find_rb_functions(lines)
    else:
        starts = _find_c_like_functions(lines)

    funcs = []
    for idx, (name, start) in enumerate(starts):
        end = starts[idx + 1][1] - 1 if idx + 1 < len(starts) else len(lines) - 1
        funcs.append((name, start, end))
    return funcs


def _measure_depth_by_ext(clean_source: str, ext: str) -> int:
    if ext in (".c", ".h", ".cpp", ".hpp", ".cc", ".java", ".cs", ".go", ".rs", ".kt", ".swift", ".js", ".ts"):
        return _measure_max_brace_depth(clean_source)
    return _measure_max_indent_depth(clean_source)


def _check_polyglot_cheats(source: str, ext: str, filepath: str) -> List[Dict[str, Any]]:
    violations = []
    family = _EXT_TO_CHEAT_FAMILY.get(ext)
    if family and family in _CHEAT_PATTERNS:
        for pattern, label in _CHEAT_PATTERNS[family]:
            for m in pattern.finditer(source):
                line_no = source[:m.start()].count('\n') + 1
                violations.append({
                    "rule": f"l4/polyglot-cheat-{family}",
                    "cwe": "CWE-ANTI-SLOP",
                    "severity": "HIGH",
                    "file": filepath,
                    "line": line_no,
                    "msg": f"[L4 CHEAT DETECTED] {label} in '{filepath}'.",
                })
    return violations


def _check_whole_file_metrics(clean_source: str, ext: str, filepath: str, branch_keywords: frozenset, max_complexity: int, max_nesting: int) -> List[Dict[str, Any]]:
    violations = []
    all_complexity = _count_branches(clean_source, branch_keywords)
    if all_complexity > max_complexity:
        violations.append({
            "rule": "l4/polyglot-complexity",
            "cwe": "CWE-ANTI-SLOP",
            "severity": "HIGH",
            "file": filepath,
            "line": 1,
            "msg": f"[L4 COMPLEXITY] File complexity ~{all_complexity} (limit {max_complexity}).",
        })
    depth = _measure_depth_by_ext(clean_source, ext)
    if depth > max_nesting:
        violations.append({
            "rule": "l4/polyglot-nesting",
            "cwe": "CWE-ANTI-SLOP",
            "severity": "HIGH",
            "file": filepath,
            "line": 1,
            "msg": f"[L4 NESTING] Max nesting depth ~{depth} (limit {max_nesting}).",
        })
    return violations


def _check_function_metrics(funcs: List[Tuple[str, int, int]], clean_source: str, ext: str, filepath: str, branch_keywords: frozenset, max_complexity: int, max_nesting: int, max_func_lines: int) -> List[Dict[str, Any]]:
    violations = []
    lines = clean_source.splitlines()
    for func_name, start, end in funcs:
        func_body = "\n".join(lines[start:end + 1])
        func_lines = end - start + 1
        complexity = _count_branches(func_body, branch_keywords)
        depth = _measure_depth_by_ext(func_body, ext)
        if complexity > max_complexity:
            violations.append({
                "rule": "l4/polyglot-complexity",
                "cwe": "CWE-ANTI-SLOP",
                "severity": "HIGH",
                "file": filepath,
                "line": start + 1,
                "msg": f"[L4 COMPLEXITY] Function '{func_name}' complexity ~{complexity} (limit {max_complexity}).",
            })
        if depth > max_nesting:
            violations.append({
                "rule": "l4/polyglot-nesting",
                "cwe": "CWE-ANTI-SLOP",
                "severity": "HIGH",
                "file": filepath,
                "line": start + 1,
                "msg": f"[L4 NESTING] Function '{func_name}' max nesting ~{depth} (limit {max_nesting}).",
            })
        if func_lines > max_func_lines:
            violations.append({
                "rule": "l4/polyglot-func-length",
                "cwe": "CWE-ANTI-SLOP",
                "severity": "MEDIUM",
                "file": filepath,
                "line": start + 1,
                "msg": f"[L4 LENGTH] Function '{func_name}' is {func_lines} lines (limit {max_func_lines}).",
            })
    return violations


def check_polyglot_complexity(
    source: str,
    filepath: str,
    max_complexity: int = 15,
    max_nesting: int = 5,
    max_func_lines: int = 150,
) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    L4 Polyglot Anti-Slop Engine:
    Checks complexity, nesting, function length, and cheat patterns
    for all supported language extensions.
    """
    import os
    ext = os.path.splitext(filepath)[1].lower()
    if ext not in _LANG_CONFIG:
        return True, []

    branch_keywords, _, _ = _LANG_CONFIG[ext]
    clean_source = _strip_strings_and_comments(source, ext)
    violations = _check_polyglot_cheats(source, ext, filepath)

    funcs = _split_into_functions(clean_source, ext)
    if not funcs:
        violations.extend(_check_whole_file_metrics(clean_source, ext, filepath, branch_keywords, max_complexity, max_nesting))
    else:
        violations.extend(_check_function_metrics(funcs, clean_source, ext, filepath, branch_keywords, max_complexity, max_nesting, max_func_lines))

    return len(violations) == 0, violations


def _scan_diff_line_cheats(content: str, current_ext: str, current_file: str, line_num: int) -> List[Dict[str, Any]]:
    violations = []
    family = _EXT_TO_CHEAT_FAMILY.get(current_ext)
    if not family or family not in _CHEAT_PATTERNS:
        return violations
    for pattern, label in _CHEAT_PATTERNS[family]:
        if pattern.search(content):
            violations.append({
                "rule": f"l4/polyglot-cheat-{family}",
                "cwe": "CWE-ANTI-SLOP",
                "severity": "HIGH",
                "file": current_file,
                "line": line_num,
                "msg": f"[L4 CHEAT DETECTED] {label}",
            })
    return violations


def check_polyglot_cheats_in_diff(diff_text: str) -> List[Dict[str, Any]]:
    """
    Scan a git diff for language-specific cheat patterns in added lines.
    Useful as a pre-commit gate without full file access.
    """
    violations: List[Dict[str, Any]] = []
    current_file = ""
    current_ext = ""
    line_num = 0

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
            import os
            current_ext = os.path.splitext(current_file)[1].lower()
            line_num = 0
            continue
        if line.startswith("@@"):
            m = re.search(r'\+(\d+)', line)
            line_num = int(m.group(1)) if m else line_num
            continue
        if line.startswith("+") and not line.startswith("+++"):
            line_num += 1
            violations.extend(_scan_diff_line_cheats(line[1:], current_ext, current_file, line_num))
        elif not line.startswith("-"):
            line_num += 1

    return violations
