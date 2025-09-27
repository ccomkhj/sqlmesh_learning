import pandas as pd
import boto3
from botocore.exceptions import ClientError
from sqlmesh import model
from sqlmesh.core.model import IncrementalByTimeRangeKind


@model(
    "covid_demo.us_daily_raw",
    kind=IncrementalByTimeRangeKind(time_column="timestamp"),
    start="2020-01-01",
    cron=None,
    columns={
        "date": "int",
        "states": "int",
        "positive": "double",
        "negative": "double",
        "pending": "double",
        "hospitalizedCurrently": "double",
        "hospitalizedCumulative": "double",
        "inIcuCurrently": "double",
        "inIcuCumulative": "double",
        "onVentilatorCurrently": "double",
        "onVentilatorCumulative": "double",
        "dateChecked": "varchar",
        "death": "double",
        "hospitalized": "double",
        "totalTestResults": "bigint",
        "lastModified": "varchar",
        "recovered": "double",
        "total": "bigint",
        "posNeg": "bigint",
        "deathIncrease": "bigint",
        "hospitalizedIncrease": "bigint",
        "negativeIncrease": "bigint",
        "positiveIncrease": "bigint",
        "totalTestResultsIncrease": "bigint",
        "hash": "varchar",
        "timestamp": "date",
    },
    grain=["date", "states"],
)
def execute(context, start, end, execution_time, **kwargs):
    """
    Load COVID-19 US daily data directly from S3 using boto3
    Filters data based on start and end date parameters
    """

    def read_public_csv(bucket: str, key: str, **read_csv_kwargs) -> pd.DataFrame:
        """Stream a public S3 CSV into pandas via boto3 (anonymous)."""
        from botocore import UNSIGNED
        from botocore.client import Config

        s3 = boto3.client("s3", config=Config(signature_version=UNSIGNED))
        try:
            s3.head_object(Bucket=bucket, Key=key)
        except ClientError as e:
            raise FileNotFoundError(f"s3://{bucket}/{key} is not accessible.") from e

        obj = s3.get_object(Bucket=bucket, Key=key)
        return pd.read_csv(obj["Body"], **read_csv_kwargs)

    # Download data directly from S3
    df = read_public_csv(
        "covid19-lake",
        "rearc-covid-19-testing-data/csv/us_daily/us_daily.csv",
        low_memory=False,
    )

    # Add timestamp column
    df["timestamp"] = pd.to_datetime(
        df["date"].astype(str), format="%Y%m%d", errors="coerce"
    )

    # Filter data based on SQLMesh time interval (start and end parameters)
    if start is not None and end is not None:
        # Convert start/end to pandas datetime and make timezone-naive for comparison
        start_date = pd.to_datetime(start).tz_localize(None)
        end_date = pd.to_datetime(end).tz_localize(None)

        # Filter the dataframe to only include data in the time interval
        df = df[(df["timestamp"] >= start_date) & (df["timestamp"] <= end_date)]

        print(
            f"Processing US daily data: {len(df)} rows between {start_date.date()} and {end_date.date()}"
        )
    else:
        print(f"Processing all US daily data: {len(df)} rows")

    return df
