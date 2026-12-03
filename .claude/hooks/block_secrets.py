#!/usr/bin/env python3
"""PreToolUse Security Guardrail Hook.

Blocks writing hardcoded secrets (API keys, tokens, passwords) into repository files
and blocks dangerous shell commands before execution.

Supports both Claude Code hook JSON on stdin and direct CLI invocation:
    python .claude/hooks/block_secrets.py --file path/to/file.py
    python .claude/hooks/block_secrets.py --command "rm -rf /"
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

SECRET_PATTERNS: List[Tuple[str, str]] = [
    ("OpenAI / Anthropic API Key", r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    ("GitHub Personal Access Token", r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    ("AWS Access Key ID", r"\bAKIA[0-9A-Z]{16}\b"),
    ("Bearer Token", r"Bearer\s+[A-Za-z0-9\-._~+/]{20,}=*"),
    (
        "Hardcoded API Key / Token / Secret",
        r"(?i)\b(api_key|api_token|secret_key|access_token|auth_token)\s*=\s*['\"][^'\"\s]{8,}['\"]",
    ),
    (
        "Hardcoded Private Key Block",
        r"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----",
    ),
]

DANGEROUS_COMMAND_PATTERNS: List[Tuple[str, str]] = [
    ("Recursive force delete", r"\brm\s+-(r|f|rf|fr)\b"),
    ("Windows force delete", r"(?i)\bRemove-Item\b.*-Recurse.*-Force"),
    ("Force git push", r"\bgit\s+push\b.*(--force|-f\b)"),
    ("Hard git reset", r"\bgit\s+reset\s+--hard\b"),
    ("Destructive SQL statement", r"(?i)\b(DROP\s+TABLE|DROP\s+DATABASE|TRUNCATE\s+TABLE)\b"),
]

# Allowed public demo credentials for Swag Labs training sandbox
ALLOWED_DEMO_VALUES = {"secret_sauce", "standard_user", "locked_out_user"}


def scan_text_for_secrets(content: str) -> List[str]:
    """Return a list of security violations found in text content."""
    findings: List[str] = []
    for label, pattern in SECRET_PATTERNS:
        for match in re.finditer(pattern, content):
            matched_value = match.group(0)
            if any(allowed in matched_value for allowed in ALLOWED_DEMO_VALUES):
                continue
            findings.append(f"[SECRET BLOCKED] {label}: виявлено патерн `{matched_value[:24]}...`")
    return findings


def scan_command(command: str) -> List[str]:
    """Return a list of dangerous shell command violations."""
    findings: List[str] = []
    for label, pattern in DANGEROUS_COMMAND_PATTERNS:
        if re.search(pattern, command):
            findings.append(f"[DANGEROUS COMMAND BLOCKED] {label}: `{command}`")
    return findings


def read_stdin_payload() -> dict:
    """Read optional JSON payload from stdin when invoked by an AI agent."""
    if sys.stdin.isatty():
        return {}
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Security guardrail hook for secrets and dangerous commands.")
    parser.add_argument("--file", help="Path to file to scan for hardcoded secrets.")
    parser.add_argument("--command", help="Shell command string to inspect.")
    args = parser.parse_args()

    violations: List[str] = []

    if args.file:
        target = Path(args.file)
        if target.exists() and target.is_file():
            violations.extend(scan_text_for_secrets(target.read_text(encoding="utf-8", errors="ignore")))
    elif args.command:
        violations.extend(scan_command(args.command))
    else:
        payload = read_stdin_payload()
        tool_name = payload.get("tool_name", "")
        tool_input = payload.get("tool_input", {}) or {}
        if tool_name == "Bash":
            cmd = tool_input.get("command", "")
            violations.extend(scan_command(cmd))
        elif tool_name in {"Write", "Edit"}:
            content = tool_input.get("content") or tool_input.get("new_string") or ""
            violations.extend(scan_text_for_secrets(content))

    if violations:
        print("SECURITY GUARDRAIL VIOLATION:", file=sys.stderr)
        for item in violations:
            print(f"  - {item}", file=sys.stderr)
        print("Використовуйте змінні середовища (os.getenv) замість секретів у коді.", file=sys.stderr)
        return 2

    print("[OK] Security guardrail passed: секретів та небезпечних команд не виявлено.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
