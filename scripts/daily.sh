#!/usr/bin/env bash
# Daily job: translate and publish every untranslated OpenSearch blog post.
# Safe to run while another run is active (scripts/auto.py exits if locked).
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.toolbox/bin:$HOME/.local/share/mise/shims:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
mkdir -p work
exec python3 scripts/auto.py --jobs "${JOBS:-3}" "$@" >> work/_daily.log 2>&1
