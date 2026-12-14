#!/usr/bin/env bash
echo '### EnvDoctor Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
