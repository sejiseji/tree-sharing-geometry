#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export CARGO_TARGET_DIR="$(mktemp -d "$PWD/.repro-XXXXXX")"
trap 'rm -rf "$CARGO_TARGET_DIR"' EXIT
cargo test --offline
cargo test --offline --release
cargo run --offline --release
lean Transport.lean
python3 verify.py "$@"
mkdir -p results/long
cargo run --offline --release -- results/long 600
python3 verify.py --long "$@"
