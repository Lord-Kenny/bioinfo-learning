#!/usr/bin/env python3
"""make_db.py: load a gene table and an expression table into one SQLite database."""
import argparse
import sqlite3

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Build an SQLite database from bio.tsv and expression.csv.")
    parser.add_argument("genes", help="gene table (TSV made by fasta_stats_bio.py)")
    parser.add_argument("expression", help="expression counts (CSV: gene,sample,condition,count)")
    parser.add_argument("-o", "--output", default="genes.db", help="database file (default: genes.db)")
    args = parser.parse_args()

    genes = pd.read_csv(args.genes, sep="\t")
    expression = pd.read_csv(args.expression)

    con = sqlite3.connect(args.output)            # opens the file (creates it if missing)
    genes.to_sql("genes", con, if_exists="replace", index=False)
    expression.to_sql("expression", con, if_exists="replace", index=False)
    con.close()
    print(f"genes: {len(genes)} rows, expression: {len(expression)} rows -> {args.output}")


if __name__ == "__main__":
    main()
