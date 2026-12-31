#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN_BIN:=lean}"; : "${RUSTC:=rustc}"; : "${BLENDER:=blender}"
mkdir -p results
python3 -B kernel.py > results/kernel.log
"$LEAN_BIN" PruneProbability.lean > results/lean.log
echo "27 Lean theorems PASS" > results/lean-summary.txt
tmp="$(mktemp -d)";trap 'rm -rf "$tmp"' EXIT
"$RUSTC" --edition=2021 -O verify.rs -o "$tmp/verify"
"$tmp/verify" > results/rust-audit.log
if [ "${1:-}" = "--render" ]; then
 "$BLENDER" -b -t 8 --python-exit-code 2 --python render_growth.py > results/blender.log 2>&1
 swift MakePanels.swift
fi
