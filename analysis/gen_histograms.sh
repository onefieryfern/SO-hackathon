#!/usr/bin/env bash

if [[ ! -d .venv ]]; then
    python3 -m venv .venv
    .venv/bin/pip install matplotlib
fi

find ../results -maxdepth 1 -type f -exec .venv/bin/python3 plot.py {} +
