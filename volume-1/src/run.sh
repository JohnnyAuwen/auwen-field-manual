#!/bin/bash
# full build: html -> pdf -> png proofs
set -e
cd "$(dirname "$0")/.."
.venv/bin/python src/build.py
.venv/bin/python src/render.py 2>&1 | grep -v -i warn
