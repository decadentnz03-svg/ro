set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
S=.35 node render.mjs still "$GITHUB_WORKSPACE/output" 0.5 1.5 2.5 3.5
