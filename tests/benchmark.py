"""Synthetic volume check only. Never writes the real source or report directory."""
import hashlib
import os
import uuid
from time import perf_counter

import numpy as np
import pandas as pd
import psycopg
from psycopg import sql

from src.extract import extract, parse, EXPECTED
from src.load import load
from src.transform import transform


def generate():
    demo = extract(sample=True)[0]
    parts = []
    for name, size in EXPECTED.items():
        pool = demo[demo.hotel == name]
        parts.append(pool.iloc[np.arange(size) % len(pool)])
    data = pd.concat(parts, ignore_index=True)
    data["lead_time"] = (np.arange(len(data)) // 2 % 343).astype(str)
    # Pad the synthetic fixture to mimic the source width. Column contents are invented.
    for index in range(32 - len(data.columns)):
        data[f"extra{index}"] = (np.arange(len(data)) % 127).astype(str)
    return data.to_csv(index=False, lineterminator="\n").encode()


def main():
    payload = generate()
    digest = hashlib.sha256(payload).hexdigest()
    schema = "voykii_test_" + uuid.uuid4().hex
    results = []
    try:
        for attempt in (1, 2):
            start = perf_counter()
            frame = transform(parse(payload, sample=False))
            tables = load(frame, digest, schema)
            elapsed = perf_counter() - start
            rows = tables["quality"][0]["records"]
            print(f"Synthetic run {attempt} | {rows:,} rows | {elapsed:.3f} s")
            results.append(tables)
        if results[0] != results[1] or rows != sum(EXPECTED.values()):
            raise RuntimeError("Report reconciliation failed")
        print("PASS | Five identical aggregate tables on replay")
    finally:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema)))


if __name__ == "__main__":
    main()
