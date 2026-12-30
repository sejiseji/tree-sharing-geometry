#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p results game
: "${RUSTC:=rustc}"; : "${LEAN_BIN:=lean}"
python3 -B make_geometry.py > results/geometry.log
"$LEAN_BIN" TreeColor.lean > results/lean.log
"$RUSTC" --edition=2021 --test color_core.rs -o results/color-tests
results/color-tests > results/rust-tests.log
"$RUSTC" --edition=2021 -O color_core.rs -o results/color-core
results/color-core > results/rust-audit.log
python3 -B verify_reference.py > results/python-audit.log
"$RUSTC" --edition=2021 -O budget.rs -o results/budget
results/budget > results/budget.log
if [ "${1:-}" = "--render" ]; then
  : "${GODOT:=godot}"
  "$GODOT" --headless --path game --editor --import --quit > results/import.log 2>&1
  "$GODOT" --path game --rendering-method mobile --rendering-driver metal --resolution 1280x720 --position -2000,-2000 -- --capture > results/godot.log 2>&1
fi
