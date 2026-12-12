#!/usr/bin/env python3
"""Plot per-interval syscall duration histograms from observer JSON output.

Usage:
    python3 plot.py INPUT.json [INPUT2.json ...]

For each input file, writes one PNG per sample line (histogram of the 5
duration buckets) into a folder named after the input file (minus its
extension), created next to the input file. All graphs of one input file
share the same y-axis scale. Lines without "syscall_duration_histogram"
(extras lines, event lines, blank lines) are ignored.
"""

import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")  # render without a display
import matplotlib.pyplot as plt

BUCKET_LABELS = ["<10us", "<100us", "<1ms", "<10ms", ">=10ms"]


def parse_samples(path):
    """Return the JSON objects of `path` that carry histogram data."""
    samples = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj.get("syscall_duration_histogram"), list):
                samples.append(obj)
    return samples


def plot_file(path):
    samples = parse_samples(path)
    if not samples:
        print(f"{path}: no histogram samples found, skipping",
              file=sys.stderr)
        return

    # One shared y-axis for every graph of this file, so samples are
    # visually comparable.
    ymax = max(max(s["syscall_duration_histogram"]) for s in samples)
    if ymax <= 0:
        ymax = 1

    base = os.path.splitext(os.path.basename(path))[0]
    outdir = os.path.join(os.path.dirname(os.path.abspath(path)), base)
    shutil.rmtree(outdir, ignore_errors=True)
    os.makedirs(outdir, exist_ok=True)

    for i, s in enumerate(samples, start=1):
        hist = s["syscall_duration_histogram"]
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.bar(range(len(hist)), hist, color="#670420", edgecolor="black")
        ax.set_xticks(range(len(BUCKET_LABELS)))
        ax.set_xticklabels(BUCKET_LABELS)
        ax.set_xlabel("syscall duration")
        ax.set_ylabel("syscalls per second")
        ax.set_ylim(0, ymax * 1.1)
        ax.set_title(f"{base}: pid {s.get('pid', '?')}  "
                     f"timestamp {s.get('timestamp', '?')}  "
                     f"({i}/{len(samples)})", fontsize=10)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"sample-{i:02d}.png"), dpi=120)
        plt.close(fig)

    print(f"{path}: wrote {len(samples)} PNGs to {outdir}/")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} INPUT.json [INPUT2.json ...]",
              file=sys.stderr)
        return 1
    for path in sys.argv[1:]:
        plot_file(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
