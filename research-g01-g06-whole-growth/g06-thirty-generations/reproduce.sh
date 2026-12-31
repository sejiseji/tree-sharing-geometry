#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${BLENDER:=blender}"; : "${RUSTC:=rustc}"; export RUSTC
"$BLENDER" -b -t 8 --python-exit-code 2 --python render_refined.py > results-refined/blender.log 2>&1
python3 -B audit.py > results-refined/independent-audit.log
swift MakePanels.swift
for n in broad open lean; do swift MakeVideo.swift "$n" > "results-refined/$n-video.log"; done
