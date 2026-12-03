#!/usr/bin/env python3
"""PostToolUse Code Quality & QA Anti-Pattern Hook.

Runs flake8 and deterministic AST/regex checks on modified Python files:
  1. Forbids `time.sleep()` in UI tests, Page Objects, and Behave steps.
  2. Forbids absolute XPath locators (`/html/...`).
  3. Ensures every `test_*` function contains at least one `assert` or `pytest.raises`.
  4. Runs `flake8` (max-line-length=120) for PEP 8 compliance.

Supports both Claude Code hook JSON on stdin and direct CLI invocation:
    python .claude/hooks/lint_and_check.py --file tests/ui/test_login_ui.py
"""

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List


def check_qa_antipatterns(file_path: Path) -> List[str]:
    """Inspect a Python file for QA anti-patterns."""
    issues: List[str] = []
    source = file_path.read_text(encoding="utf-8", errors="ignore")
    normalized = file_path.as_posix().lower()

    is_ui_file = any(part in normalized for part in ("pages/", "tests/ui/", "features/"))
    is_test_file = file_path.name.startswith("test_")

    # 1. Ban time.sleep() / sleep() calls in UI files (AST-based to ignore docstrings/comments)
    try:
        tree = ast.parse(source, filename=str(file_path))
    except SyntaxError as exc:
        issues.append(f"{file_path}:{exc.lineno}: синтаксична помилка Python: {exc.msg}")
        return issues

    if is_ui_file:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                is_sleep_call = (
                    (isinstance(func, ast.Attribute) and func.attr == "sleep")
                    or (isinstance(func, ast.Name) and func.id == "sleep")
                )
                if is_sleep_call:
                    issues.append(
                        f"{file_path}:{node.lineno}: заборонено використання time.sleep() у UI-коді "
                        "— застосуйте WebDriverWait."
                    )

    # 2. Ban absolute XPath
    if re.search(r"""['"]/html/body""", source):
        issues.append(
            f"{file_path}: виявлено абсолютний XPath (/html/body...) — використовуйте відносні CSS/data-test локатори."
        )

    # 3. Ban direct Selenium locators inside tests/ui/
    if "tests/ui/" in normalized and re.search(r"\bBy\.(ID|XPATH|CSS_SELECTOR|CLASS_NAME)\b", source):
        issues.append(
            f"{file_path}: порушення POM — локатори By.* мають зберігатися в pages/, а не в tests/ui/."
        )

    # 4. Ensure every test_* function has an assertion or pytest.raises
    if is_test_file:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                has_assert = any(isinstance(sub, ast.Assert) for sub in ast.walk(node))
                has_raises = "pytest.raises" in ast.unparse(node) if hasattr(ast, "unparse") else False
                if not (has_assert or has_raises):
                    issues.append(
                        f"{file_path}:{node.lineno}: тест `{node.name}` не містить assert або pytest.raises."
                    )

    return issues


def run_flake8(file_path: Path) -> List[str]:
    """Run flake8 on the given file and return any lint messages."""
    cmd = [sys.executable, "-m", "flake8", "--max-line-length=120", str(file_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        lines = [line.strip() for line in (result.stdout + "\n" + result.stderr).splitlines() if line.strip()]
        return [f"[flake8] {line}" for line in lines]
    return []


def resolve_target_from_stdin() -> List[Path]:
    """Extract edited file path from Claude Code PostToolUse stdin JSON."""
    if sys.stdin.isatty():
        return []
    raw = sys.stdin.read().strip()
    if not raw:
        return []
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return []
    tool_input = payload.get("tool_input", {}) or {}
    file_path = tool_input.get("file_path") or tool_input.get("path")
    if file_path:
        return [Path(file_path)]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Post-edit linter and QA anti-pattern checker.")
    parser.add_argument("--file", nargs="*", help="Python file(s) to check.")
    args = parser.parse_args()

    targets = [Path(f) for f in args.file] if args.file else resolve_target_from_stdin()
    py_targets = [p for p in targets if p.exists() and p.suffix == ".py"]

    if not py_targets:
        print("[OK] Немає Python-файлів для перевірки.")
        return 0

    all_issues: List[str] = []
    for path in py_targets:
        all_issues.extend(check_qa_antipatterns(path))
        all_issues.extend(run_flake8(path))

    if all_issues:
        print("CODE QUALITY HOOK FAILED:", file=sys.stderr)
        for issue in all_issues:
            print(f"  - {issue}", file=sys.stderr)
        return 2

    print(f"[OK] Code quality hook passed для {len(py_targets)} файл(ів): flake8 та QA-перевірки чисті.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
