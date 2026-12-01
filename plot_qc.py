#!/usr/bin/env python3
"""plot_qc.py: three QC plots for a pair of FASTQ files."""
import argparse
import gzip
import os

import matplotlib
matplotlib.use("Agg")                 # draw straight to files; no window needed (works in WSL)
import matplotlib.pyplot as plt
import pandas as pd
from Bio import SeqIO


def quality_by_position(path):
    """Return the mean Phred quality at each read position (index 0 = 1st base)."""
    sums = []
    counts = []
    with gzip.open(path, "rt") as handle:
        for record in SeqIO.parse(handle, "fastq"):
            for i, q in enumerate(record.letter_annotations["phred_quality"]):
                if i == len(sums):    # first time we see this position: make room for it
                    sums.append(0)
                    counts.append(0)
                sums[i] += q
                counts[i] += 1
    return [s / c for s, c in zip(sums, counts)]


def main():
    parser = argparse.ArgumentParser(description="QC plots: quality by position, mean-quality and GC histograms.")
    parser.add_argument("stats", help="read_stats.csv made by read_stats.py")
    parser.add_argument("r1", help="R1 FASTQ file (.fastq.gz)")
    parser.add_argument("r2", help="R2 FASTQ file (.fastq.gz)")
    parser.add_argument("-o", "--outdir", default="results", help="folder for the PNG files (default: results)")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    df = pd.read_csv(args.stats)
    n = len(df[df["read"] == "R1"])

    # 1. Line plot: mean quality at each position along the read
    fig, ax = plt.subplots(figsize=(8, 4))
    for label, path in [("R1", args.r1), ("R2", args.r2)]:
        means = quality_by_position(path)
        positions = range(1, len(means) + 1)
        ax.plot(positions, means, label=label)
        print(f"{label}: mean Q at position 1 = {means[0]:.2f}, at position {len(means)} = {means[-1]:.2f}")
    ax.axhline(30, color="grey", linestyle="--", label="Q30")
    ax.set_xlabel("position in read (bp)")
    ax.set_ylabel("mean Phred quality")
    ax.set_title(f"Quality by position (simulated data, {n:,} reads per file)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "quality_by_position.png"), dpi=150)
    plt.close(fig)

    # 2. Histogram: mean quality of each read, R1 and R2 on top of each other
    fig, ax = plt.subplots(figsize=(8, 4))
    q_bins = [32.905 + 0.05 * i for i in range(45)]   # SAME edges for R1 and R2; each bar is 0.05 Q wide
    for label in ["R1", "R2"]:
        subset = df[df["read"] == label]
        ax.hist(subset["mean_q"], bins=q_bins, alpha=0.5, label=label)
    ax.set_xlabel("mean Phred quality of a read")
    ax.set_ylabel("number of reads")
    ax.set_title(f"Mean quality per read (simulated data, {n:,} reads per file)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "mean_quality_hist.png"), dpi=150)
    plt.close(fig)

    # 3. Histogram: GC % of each read (a 100 bp read can only have whole-number GC %)
    fig, ax = plt.subplots(figsize=(8, 4))
    gc_bins = [x - 0.5 for x in range(25, 77)]          # edges at 24.5, 25.5 ...: one bar per whole GC %
    ax.hist(df["gc_pct"], bins=gc_bins, color="tab:green")
    ax.axvline(df["gc_pct"].mean(), color="black", linestyle="--",
               label=f"mean = {df['gc_pct'].mean():.2f} %")
    ax.set_xlabel("GC content of a read (%)")
    ax.set_ylabel("number of reads")
    ax.set_title(f"GC content per read, R1 + R2 (simulated data, {len(df):,} reads)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "gc_hist.png"), dpi=150)
    plt.close(fig)

    print(f"wrote 3 plots to {args.outdir}/")


if __name__ == "__main__":
    main()
