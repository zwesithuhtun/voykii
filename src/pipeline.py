"""Command-line entry point for Voykii."""
import argparse
import csv
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from .extract import ROOT, extract
from .load import load
from .transform import transform


def report(tables, digest, elapsed, sample):
    hotels = tables["hotel_summary"]
    quality = tables["quality"][0]
    count = quality["records"]
    flagged = sum(h["flagged"] for h in hotels)
    leader = max(hotels, key=lambda h: h["flagged_pct"])
    other = min(hotels, key=lambda h: h["flagged_pct"])
    gap = leader["flagged_pct"] - other["flagged_pct"]
    comparison = (f'{leader["hotel"]} had a higher flagged share than {other["hotel"]} '
                  f'by {gap:.2f} percentage points.' if gap else "The flag rates were equal.")
    label = "Synthetic example" if sample else "Hotel booking demand"
    source = ("Eight invented records for testing only." if sample else
              "[TidyTuesday, February 2020](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11)")
    lines = [
        f"# Voykii · {label}", "", source, "",
        f"**{count:,} bookings** · {flagged:,} cancellation flags ({100 * flagged / count:.2f}%)",
        "", comparison, "",
        "| Hotel | Bookings | Flagged % | Canceled | No-show | Stays valued | Estimated value |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for h in hotels:
        amount = h["estimated_value"]
        formatted = "—" if amount is None else f"{amount:,.2f}"
        lines.append(f'| {h["hotel"]} | {h["bookings"]:,} | {h["flagged_pct"]:.2f}% '
                     f'| {h["cancellations"]:,} | {h["no_shows"]:,} | {h["valued_stays"]:,} | {formatted} |')
    lines.extend([
        "", "The source flag can include no-shows. The outcome columns use final reservation status. "
        "Value sums the daily rate times nights for checked-out stays with positive nights and a "
        "nonnegative rate. It estimates stay value in source currency. Payments are unavailable.",
        "", "## Quality review", "",
        "Flags can overlap. The pipeline preserves all records, including every member of a repeated group.",
        "", "| Check | Rows | Share |", "|---|---:|---:|"
    ])
    for key, value in quality.items():
        if key != "records":
            lines.append(f'| {key.replace("_"," ").capitalize()} | {value:,} | {100 * value / count:.3f}% |')
    lines.extend(["", "## Run evidence", "",
                  "PostgreSQL totals matched the input by hotel for rows, flags and nights.",
                  "", f"- Elapsed time through reconciliation and SQL queries was {elapsed:.3f} seconds.",
                  f"- Generated at {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
                  f"- Source SHA-256 `{digest}`", "",
                  " · ".join(f'[{name.replace("_", " ")}]({name}.csv)' for name in tables), ""])
    return "\n".join(lines)


def export(tables, folder: Path, summary):
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        target = folder / (name + ".csv")
        tmp = target.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        tmp.replace(target)
    tmp = folder / "summary.tmp"
    tmp.write_text(summary, encoding="utf-8")
    tmp.replace(folder / "summary.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", help="Use a separate eight-row demo")
    sample = parser.parse_args().sample
    if not os.getenv("DATABASE_URL"):
        parser.error("Set DATABASE_URL or use docker compose run --rm --build pipeline")
    start = time.perf_counter()
    df, digest = extract(sample)
    print(f"Extracted {len(df):,} rows from {'the sample' if sample else 'hotels.csv'}")
    clean = transform(df)
    tables = load(clean, digest, "voykii_example" if sample else "voykii")
    summary = report(tables, digest, time.perf_counter() - start, sample)
    folder = ROOT / "reports" / ("example" if sample else "latest")
    export(tables, folder, summary)
    print(summary)
    print(f"PASS | Open {folder.relative_to(ROOT)}/summary.md")


if __name__ == "__main__":
    main()
