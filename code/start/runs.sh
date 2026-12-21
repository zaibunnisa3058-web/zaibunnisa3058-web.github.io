#!/usr/bin/env bash
# Launch from a directory containing cases.py, with an active OpenFOAM v1912 environment.
set -eu
mkdir -p runs
run_case() { python3 cases.py "runs/$1" "${@:2}"; }
run_case a40
run_case b40 --mesh control
run_case a40half --dt .0025
run_case b40half --mesh control --dt .0025
run_case a41 --re 41
run_case b41 --mesh control --re 41
run_case a41half --re 41 --dt .0025
run_case b41half --mesh control --re 41 --dt .0025
run_case a40ref --re 40 --scale 1.5 --dt .0025 --interval .5
run_case a41ref --re 41 --scale 1.5 --dt .0025 --interval .5
