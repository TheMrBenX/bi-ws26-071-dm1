#!/usr/bin/env python3
"""
Reproducible, severity-stratified, nested samples of the US Accidents dataset.

Source : US Accidents (2016-2023), Moosavi et al.
         https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents
         License CC BY-NC-SA 4.0 -- samples may be shared non-commercially with
         attribution and under the same license (keep this header with them).

Method
  * Every record gets a pseudo-random key = BLAKE2b-64 hash of (SALT + ID).
    The key depends only on the record's ID, so the sample is identical on every
    machine, independent of chunk size, row order or library versions.
  * Stratified by Severity with proportional allocation (largest-remainder
    rounding), so each sample keeps the class distribution of the full dataset.
  * Within each class the records with the smallest keys are taken, which makes
    the samples nested: the 50k sample is a subset of the 100k sample.
  * Rows are copied verbatim (read as text), in their original order.
  * A manifest (JSON) records SHA-256 checksums, counts per class and settings,
    for the provenance of the notebook.

Usage
  python sample_us_accidents.py [path/to/US_Accidents_March23.csv] [outdir]
"""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "US_Accidents_March23.csv")
OUTDIR = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
SIZES = [50_000, 100_000]          # sample sizes to produce
SALT = "us-accidents-sample-v1"    # fixed; changing it gives a different sample
CHUNK = 500_000                    # rows per chunk while reading (memory only)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def key_of(record_id: str) -> int:
    digest = hashlib.blake2b((SALT + record_id).encode(), digest_size=8).digest()
    return int.from_bytes(digest, "big")


def allocate(counts: pd.Series, n: int) -> pd.Series:
    """Proportional allocation of n over classes, largest-remainder rounding."""
    exact = counts / counts.sum() * n
    alloc = np.floor(exact).astype(int)
    rest = n - int(alloc.sum())
    top = (exact - alloc).sort_values(ascending=False).index[:rest]
    alloc[top] += 1
    return alloc


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)

    # Pass 1: ID and Severity of every record, plus its random key.
    print(f"Pass 1/2: reading ID and Severity from {SRC} ...")
    parts = []
    for ch in pd.read_csv(SRC, usecols=["ID", "Severity"], dtype=str,
                          chunksize=CHUNK):
        ids = ch["ID"].to_numpy()
        keys = np.fromiter((key_of(i) for i in ids), dtype=np.uint64,
                           count=len(ids))
        parts.append(pd.DataFrame({"ID": ids,
                                   "Severity": ch["Severity"].astype(int).to_numpy(),
                                   "key": keys}))
    index = pd.concat(parts, ignore_index=True)
    assert index["ID"].is_unique, "IDs are not unique"
    counts = index["Severity"].value_counts().sort_index()
    print(f"  {len(index):,} records; per severity: {counts.to_dict()}")

    # Rank records by key within each severity class.
    index = index.sort_values("key", kind="mergesort")
    rank = index.groupby("Severity").cumcount()

    selected, allocations = {}, {}
    for n in SIZES:
        alloc = allocate(counts, n)
        mask = rank < index["Severity"].map(alloc)
        selected[n] = set(index.loc[mask, "ID"])
        allocations[n] = alloc
        assert len(selected[n]) == n
    small, large = min(SIZES), max(SIZES)
    assert selected[small] <= selected[large], "samples are not nested"
    del index, rank

    # Pass 2: copy the selected rows verbatim.
    print("Pass 2/2: extracting the selected rows ...")
    out = {n: [] for n in SIZES}
    for ch in pd.read_csv(SRC, dtype=str, keep_default_na=False,
                          chunksize=CHUNK):
        hit = ch[ch["ID"].isin(selected[large])]
        for n in SIZES:
            out[n].append(hit[hit["ID"].isin(selected[n])])

    print("Computing checksum of the source file ...")
    manifest = {
        "source": {
            "dataset": "US Accidents (2016-2023), Moosavi et al.",
            "url": "https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents",
            "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
            "file": SRC.name,
            "sha256": sha256(SRC),
            "rows": int(counts.sum()),
            "rows_per_severity": {str(k): int(v) for k, v in counts.items()},
        },
        "method": ("Stratified by Severity, proportional allocation with "
                   "largest-remainder rounding; within each class the records "
                   "with the smallest BLAKE2b-64(SALT + ID) keys; samples nested; "
                   "rows copied verbatim in original order."),
        "salt": SALT,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "samples": [],
    }
    for n in SIZES:
        df = pd.concat(out[n], ignore_index=True)
        assert len(df) == n
        path = OUTDIR / f"us_accidents_sample_{n // 1000}k.csv"
        df.to_csv(path, index=False)
        per_class = df["Severity"].astype(int).value_counts().sort_index()
        assert per_class.equals(allocations[n].astype(per_class.dtype)
                                .reindex(per_class.index))
        manifest["samples"].append({
            "file": path.name,
            "rows": n,
            "rows_per_severity": {str(k): int(v) for k, v in per_class.items()},
            "sha256": sha256(path),
        })
        print(f"  wrote {path} ({n:,} rows): {per_class.to_dict()}")

    mpath = OUTDIR / "us_accidents_sample_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2))
    print(f"  wrote {mpath}")


if __name__ == "__main__":
    main()
