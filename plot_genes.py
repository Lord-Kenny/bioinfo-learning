#!/usr/bin/env python3
"""plot_genes.py: bar chart of GC% per gene"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")                 # draw straight to files; no window needed (works in WSL)
import matplotlib.pyplot as plt
import pandas as pd
from Bio import SeqIO

def main():
    parser = argparse.ArgumentParser(description="Bar chart of GC% per gene")
    parser.add_argument("-path", help="path to TSV file")
    parser.add_argument("-o", "--outdir", default="results", help="folder for the bar chart (default: results)")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    df = pd.read_csv(args.path, sep="\t")

    # Histogram: mean quality of each read, R1 and R2 on top of each other
    fig, ax = plt.subplots(figsize=(8, 4))

    ax.bar(df["name"], df["gc_pct"])
    ax.axhline(50, color="black", linestyle="--",
               label=f"threshold = 50 %")
    ax.set_xlabel("Gene")
    ax.set_ylabel("GC %")
    ax.set_title(f"GC % of Genes in Table")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(args.outdir, "gene_gc_bar.png"), dpi=150)
    plt.close(fig)

    print(f"Bar chart saved in {args.outdir}/")


if __name__ == "__main__":
    main()
