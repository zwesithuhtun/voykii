"""Turn a raw snapshot into one staging row per source record."""
import calendar

import pandas as pd

MONTHS = {month: number for number, month in enumerate(calendar.month_name) if number}


def clean_text(column):
    return column.str.strip().replace(["", "NA", "NULL", "N/A"], pd.NA)


def integer(df, key, nullable=False):
    values = pd.to_numeric(clean_text(df[key]), errors="raise")
    if (not nullable and values.isna().any()) or (values < 0).any() or (values % 1 != 0).any():
        raise ValueError(f"Invalid {key}: expected whole non-negative numbers")
    return values.astype("Int64")


def transform(df):
    out = pd.DataFrame(index=df.index)
    # This number identifies a record inside one snapshot, not a person or booking.
    out["source_row"] = range(1, len(df) + 1)
    out["repeat_candidate"] = df.duplicated(keep=False)
    out["hotel"] = clean_text(df["hotel"])
    out["channel"] = clean_text(df["distribution_channel"]).fillna("Unknown")
    out["country"] = clean_text(df["country"]).fillna("Unknown")
    if not out["hotel"].isin(["City Hotel", "Resort Hotel"]).all():
        raise ValueError("Unexpected hotel")
    month = clean_text(df["arrival_date_month"]).map(MONTHS)
    out["arrival"] = pd.to_datetime({
        "year": integer(df, "arrival_date_year").astype(int),
        "month": month,
        "day": integer(df, "arrival_date_day_of_month").astype(int),
    }, errors="coerce")
    if out["arrival"].isna().any():
        raise ValueError("Invalid arrival date")
    out["lead_days"] = integer(df, "lead_time")
    out["status"] = clean_text(df["reservation_status"]).str.lower()
    canceled = integer(df, "is_canceled")
    if not (out["status"].isin(["check-out", "canceled", "no-show"]).all()
            and canceled.isin([0, 1]).all()):
        raise ValueError("Unexpected reservation status or cancellation flag")
    out["is_canceled"] = canceled.eq(1)

    # Missing children means that the group size is unknown, even if adults is present.
    children = integer(df, "children", nullable=True)
    out["children_missing"] = children.isna()
    out["agent_missing"] = clean_text(df["agent"]).isna()
    out["total_guests"] = integer(df, "adults") + children + integer(df, "babies")
    out["total_nights"] = (integer(df, "stays_in_week_nights")
                           + integer(df, "stays_in_weekend_nights"))
    out["adr"] = pd.to_numeric(clean_text(df["adr"]), errors="raise")
    if out["adr"].isna().any() or out["adr"].abs().eq(float("inf")).any():
        raise ValueError("Missing or infinite daily rate")
    return out
