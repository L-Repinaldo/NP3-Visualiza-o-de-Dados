import pandas as pd


def filter_data(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
    products: list | None = None,
    time_of_day: list | None = None,
    cash_type: list | None = None,
    columns: list[str] | None = None,) -> pd.DataFrame:

    mask = pd.Series(True, index=df.index)

    if start_date:
        mask &= df["Date"] >= pd.Timestamp(start_date)

    if end_date:
        mask &= df["Date"] < (
            pd.Timestamp(end_date) + pd.Timedelta(days=1)
        )

    if products:
        mask &= df["coffee_name"].isin(products)

    if time_of_day:
        mask &= df["Time_of_Day"].isin(time_of_day)

    if cash_type:
        mask &= df["cash_type"].isin(cash_type)

    filtered_df = df.loc[mask]

    if columns:
        filtered_df = filtered_df.loc[:, columns]

    return filtered_df