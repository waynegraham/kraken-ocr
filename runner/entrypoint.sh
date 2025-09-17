#!/usr/bin/env bash
set -euo pipefail

# Ensure directories exist
mkdir -p /workspace/data /workspace/out

# Forward Kraken to GPU if requested
if [[ "${DEVICE:-cpu}" == "cuda" ]]; then
  export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}
fi

# Start the Python watcher
exec python3 /workspace/runner/watcher.py