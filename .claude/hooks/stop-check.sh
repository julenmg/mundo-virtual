#!/usr/bin/env bash
# Stop hook: exit code 2 hands the work back to the agent, with stderr as the reason.
# It blocks on every attempt; Claude Code itself gives up after 8 blocks in a row.
set -uo pipefail

cd "${CLAUDE_PROJECT_DIR:?}" || exit 2

if ! output=$(make check 2>&1); then
  printf 'make check is failing. Fix it before finishing.\n\n%s\n' "$(tail -n 60 <<<"$output")" >&2
  exit 2
fi
