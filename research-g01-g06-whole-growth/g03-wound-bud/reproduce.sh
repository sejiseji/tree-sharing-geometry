#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN_BIN:=lean}"; : "${RUSTC:=rustc}"; : "${BLENDER:=blender}"
export RUSTC
mkdir -p results
python3 -B bud_kernel.py > results/kernel.log
python3 -B cut_graph.py > results/cut-graph.log
python3 -B cut_clearance.py > results/cut-clearance.log
"$LEAN_BIN" BudWound.lean > results/lean.log
python3 -B independent_audit.py > results/rust-audit.log
if [ "${1:-}" = "--render" ]; then
 "$BLENDER" -b -t 8 --python-exit-code 2 --python render_bud.py > results/blender.log 2>&1
 "$BLENDER" -b -t 8 --python-exit-code 2 --python render_partial.py > results/interior-blender.log 2>&1
 swift MakePanels.swift
fi
