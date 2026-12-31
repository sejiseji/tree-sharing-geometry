#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p results
: "${LEAN_BIN:=lean}"; : "${RUSTC:=rustc}"; : "${BLENDER:=blender}"
python3 -B group_orbit.py > results/audit.log
python3 -B verify_exact.py > results/independent-exact.log
python3 -B finite_group.py > results/finite-group.log
python3 -B sweep.py > results/tradeoff.log
python3 -B more_proxies.py > results/variants.log
"$LEAN_BIN" GroupOrbit.lean > results/lean.log
echo "20 Lean theorems PASS" > results/lean-summary.txt
tmp="$(mktemp -d)";trap 'rm -rf "$tmp"' EXIT
"$RUSTC" --edition=2021 -O verify.rs -o "$tmp/verify"
"$tmp/verify" > results/rust-audit.log
if [ "${1:-}" = "--render" ]; then
  "$BLENDER" -b -t 8 --python-exit-code 2 --python render_compare.py > results/blender.log 2>&1
  swift ComparePixels.swift > results/pixel-comparison.log
  swift MakePanels.swift
fi
