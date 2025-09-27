#!/usr/bin/env python3
"""
Pandas-only workflow to read a public S3 CSV (covid19-lake) and do light cleanup.
"""

import pandas as pd
import boto3
from botocore import UNSIGNED
from botocore.client import Config
from botocore.exceptions import ClientError


BUCKET = "covid19-lake"
KEY = "rearc-covid-19-testing-data/csv/us_daily/us_daily.csv"  # from your doc


def read_public_csv(bucket: str, key: str, **read_csv_kwargs) -> pd.DataFrame:
    """
    Stream a public S3 CSV into pandas via boto3 (anonymous).
    """
    s3 = boto3.client("s3", config=Config(signature_version=UNSIGNED))
    # Optional: HEAD to give a clearer error if the key is wrong
    try:
        s3.head_object(Bucket=bucket, Key=key)
    except ClientError as e:
        raise FileNotFoundError(f"s3://{bucket}/{key} is not accessible.") from e

    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_csv(obj["Body"], **read_csv_kwargs)


def main():
    # Read CSV directly into pandas
    df = read_public_csv(BUCKET, KEY, low_memory=False)

    # Convert YYYYMMDD (int) to datetime, keep original in 'date', set index
    if "date" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["date"].astype(str), format="%Y%m%d", errors="coerce"
        )
        df.set_index("timestamp", drop=False, inplace=True)

    # Quick sanity checks
    print("\n=== head ===")
    print(df.head())

    print("\n=== dtypes ===")
    print(df.dtypes)

    print("\n=== shape ===")
    print(df.shape)

    # Optional: quick summary on common columns if present
    cols = [
        c
        for c in ["positive", "negative", "recovered", "death", "hospitalized"]
        if c in df.columns
    ]
    if cols:
        print("\n=== describe (key columns) ===")
        print(df[cols].describe())

    # If you want to persist locally:
    # df.to_parquet("us_daily.parquet", index=False)


if __name__ == "__main__":
    main()
