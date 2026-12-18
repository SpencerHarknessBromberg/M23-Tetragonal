#!/bin/sh
# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
set -eu
cd "$(dirname "$0")"
exec python3 code/run_all.py "${1:-all}"
