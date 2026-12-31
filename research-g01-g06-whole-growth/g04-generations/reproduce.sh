#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${BLENDER:=blender}"; : "${RUSTC:=rustc}"; export RUSTC
"$BLENDER" -b -t 8 --python-exit-code 2 --python render_generations.py -- --video > results/video-render.log 2>&1
python3 -B audit.py > results/independent-audit.log
swift MakePanels.swift
swift MakeVideo.swift > results/video.log
