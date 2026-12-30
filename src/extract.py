"""Fetch once, keep the source intact, and validate its shape before caching."""
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv"
RAW = ROOT / "data/raw/hotels.csv"
SAMPLE = ROOT / "tests/bookings.csv"
EXPECTED = {"City Hotel": 79330, "Resort Hotel": 40060}
REQUIRED = {
    "hotel", "country", "distribution_channel", "is_canceled", "reservation_status",
    "arrival_date_year", "arrival_date_month", "arrival_date_day_of_month",
    "adults", "babies", "children", "stays_in_week_nights", "stays_in_weekend_nights",
    "adr", "lead_time", "agent",
}


def parse(data: bytes, *, sample: bool) -> pd.DataFrame:
    # Keep the text of all source fields for duplicate detection.
    df = pd.read_csv(io.BytesIO(data), dtype="string", keep_default_na=False,
                     encoding="utf-8-sig")
    missing = REQUIRED.difference(df.columns)
    if missing or df.empty:
        raise ValueError(f"Empty file or missing fields: {sorted(missing)}")
    if not sample and (df.shape != (119390, 32) or
                       df["hotel"].value_counts().to_dict() != EXPECTED):
        raise ValueError(f"Unexpected snapshot {df.shape}. Check data/raw/hotels.csv against {URL}")
    return df


def extract(sample=False):
    source = SAMPLE if sample else RAW
    download = not source.exists() and not sample
    if download:
        print("Downloading TidyTuesday hotels.csv ...", flush=True)
        with urlopen(URL, timeout=90) as response:
            data = response.read()
    else:
        data = source.read_bytes()
    df = parse(data, sample=sample)
    if download:
        source.parent.mkdir(parents=True, exist_ok=True)
        tmp = source.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(source)
    return df, hashlib.sha256(data).hexdigest()
