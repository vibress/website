#!/usr/bin/env bash
# Admission verification only. Operator configuration is not provisioned here.
set -euo pipefail

test "${GITHUB_REPOSITORY:-}" = vibress/website
test "${GITHUB_EVENT_NAME:-}" = workflow_dispatch
test "${GITHUB_REF:-}" = refs/heads/main
test "${GITHUB_REF_PROTECTED:-}" = true
test "${ENABLED:-}" = true
case "${EXPECTED_SHA:-}" in
  *[!0-9a-f]*|"") exit 1 ;;
esac
test "${#EXPECTED_SHA}" -eq 40
test "${EXPECTED_SHA:-}" = "${APPROVED_SHA:-}"
test "${APPROVED_SHA:-}" = "${GITHUB_SHA:-}"
