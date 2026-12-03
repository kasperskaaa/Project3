#!/usr/bin/env bash
set -euo pipefail

export HEADLESS="${HEADLESS:-1}"
python .claude/hooks/run_affected_tests.py "$@"
