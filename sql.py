#!/usr/bin/env python3
"""sql.py: run one SQL query on an SQLite database and print the result as a table."""
import argparse
import os
import sqlite3
import sys

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Run one SQL query on an SQLite database.")
    parser.add_argument("db", help="SQLite database file")
    parser.add_argument("query", help='SQL query in double quotes, e.g. "SELECT * FROM genes"')
    args = parser.parse_args()

    if not os.path.exists(args.db):                # connect() would silently create an empty file
        sys.exit(f"error: database {args.db} not found")
    con = sqlite3.connect(args.db)
    result = pd.read_sql_query(args.query, con)
    con.close()
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
