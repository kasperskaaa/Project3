#!/usr/bin/env python3
"""Stop / Pre-commit Verification Hook.

Deterministically verifies repository integrity before an AI agent finishes a task:
  1. Detects modified/added test files via git status (or runs full test suite with --all).
  2. Executes pytest on affected tests in HEADLESS=1 mode.
  3. Validates Gherkin .feature files with `behave --dry-run`.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import List


def get_changed_files() -> List[str]:
    """Return modified or untracked files from git status."""
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return []
    files: List[str] = []
    for line in result.stdout.splitlines():
        if len(line) > 3:
            files.append(line[3:].strip())
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Verification hook: pytest + behave --dry-run.")
    parser.add_argument("--all", action="store_true", help="Run full pytest suite regardless of git diff.")
    parser.add_argument("--api-only", action="store_true", help="Run only API tests for fast verification.")
    args = parser.parse_args()

    env = os.environ.copy()
    env.setdefault("HEADLESS", "1")

    changed = get_changed_files()
    affected_tests = [f for f in changed if f.startswith("tests/") and f.endswith(".py") and Path(f).exists()]

    if args.api_only:
        pytest_targets = ["tests/api"]
    elif args.all or not affected_tests:
        pytest_targets = ["tests"]
    else:
        pytest_targets = affected_tests

    print(f"[VERIFY] Запуск pytest для: {', '.join(pytest_targets)}")
    pytest_res = subprocess.run(
        [sys.executable, "-m", "pytest", *pytest_targets, "-v"],
        env=env,
        check=False,
    )
    if pytest_res.returncode != 0:
        print("[FAIL] Verification hook заблокував завершення: частина тестів pytest впала.", file=sys.stderr)
        return 2

    if Path("features").exists():
        print("[VERIFY] Перевірка синтаксису BDD-сценаріїв (behave --dry-run)...")
        behave_res = subprocess.run(
            [sys.executable, "-m", "behave", "--dry-run", "--no-summary"],
            env=env,
            check=False,
        )
        if behave_res.returncode != 0:
            print("[FAIL] Verification hook: помилка синтаксису або відсутні кроки у features/.", file=sys.stderr)
            return 2

    print("[OK] Verification hook passed: усі тести та BDD-сценарії валідні.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
