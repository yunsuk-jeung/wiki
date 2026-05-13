#!/usr/bin/env bash

TOPIC="$1"

codex exec "
Verify wiki pages related to:

$TOPIC

Check:
- unsupported claims
- contradictions
- citation quality
- duplicate concepts

Write report to:
90_Verification/${TOPIC}-verification.md
"