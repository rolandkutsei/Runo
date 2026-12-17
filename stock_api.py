# Projekt Runo
# Autorid: Kevin Reinberg ja Roland Kutsei

# pandas: https://pandas.pydata.org/docs/reference/io.html

import pandas as pd
import yfinance as yf

commodity_symbols = {
    "Kuld": "GC=F",
    "Hõbe": "SI=F",
    "Plaatina": "PL=F",
    "Vask": "HG=F",
    "Toornafta": "CL=F",
}


def get_df(stock: str, interv: str, s: str, e: str, timeo: int = 10) -> pd.DataFrame:
    df = yf.Ticker(stock)
    return df.history(
        interval=interv, start=s, end=e, timeout=timeo
    )  # võtab yahoost andmed ja loob algandmed


def get_sorted_df(dataframe: get_df) -> pd.DataFrame:
    sorted_df = dataframe.reset_index()[["Date", "Close"]]
    sorted_df = sorted_df.dropna(subset=["Close"]).reset_index(
        drop=True
    )  # eemaldab NaN read ja lähtestab indeksi
    sorted_df["Date"] = sorted_df["Date"].dt.strftime(
        "%Y-%m-%d"
    )  # teeb algandmed puhtaks jättes kujule
    sorted_df["Close"] = (
        sorted_df["Close"].round().astype(int)
    )  # kuupäev (yyyy-mm-dd) ja closing price

    return sorted_df


def get_fluctuation(
    dataframe: get_sorted_df,
) -> list[float]:  # arvutame aktsia hinna suhtelise muutuse
    starting_price = dataframe["Close"].iloc[0]  # võrreldes esimese päevaga
    fluctuations = []

    for price in dataframe["Close"]:
        percentage = ((price - starting_price) / starting_price) * 100
        fluctuations.append(round(percentage, 3))

    return fluctuations  # siit saame punktid graafiku jaoks


def add_fluctuations_to_df(fluctuations: get_fluctuation, df: get_sorted_df) -> None:
    df["Fluctuation"] = (
        fluctuations  # arvutatud muutuste lisamine olemasolevasse tabelisse
    )


def get_highest_price_info(df: get_sorted_df) -> tuple:
    percentage = max(df["Fluctuation"])
    percentage_i = df.index[df["Fluctuation"] == percentage].tolist()
    date = df["Date"].iloc[percentage_i[-1]]
    price = int(df["Close"].iloc[percentage_i[-1]])
    return (date, price, percentage_i[-1], percentage)  # leiame  kõrgeima piigi


def get_lowest_price_info(df: get_sorted_df) -> tuple:
    percentage = min(df["Fluctuation"])
    percentage_i = df.index[df["Fluctuation"] == percentage].tolist()
    date = df["Date"].iloc[percentage_i[-1]]
    price = int(df["Close"].iloc[percentage_i[-1]])
    return (date, price, percentage_i[-1], percentage)  # leiame põhja


def get_starting_price_fluctuation(df: pd.DataFrame, multiplier) -> pd.DataFrame:
    new_values = (df["Fluctuation"] / 100) * multiplier + multiplier
    df["Close"] = new_values
    return df


# (           Date  Close  Fluctuation
# 0    2025-12-12   4328        0.000
# 1    2025-12-15   4335        0.162
# 2    2025-12-16   4332        0.092
# 3    2025-12-17   4374        1.063
def main(investment: str, start: str, end: str, total: float = 0.0) -> tuple:
    commodity = commodity_symbols.get(investment, investment)

    data = get_df(commodity, "1d", start, end)
    sorted_data = get_sorted_df(data)
    fluctuations = get_fluctuation(sorted_data)
    add_fluctuations_to_df(fluctuations, sorted_data)
    # print(get_starting_price_fluctuation(sorted_data, 3))

    if total > 0:
        sorted_data["Value"] = [
            # round(total * (1 + pct / 100), 2) for pct in fluctuations
            round((1 + pct / 100), 2)
            for pct in fluctuations
        ]

    highest_info = get_highest_price_info(sorted_data)
    lowest_info = get_lowest_price_info(sorted_data)

    return (sorted_data, highest_info, lowest_info)


if __name__ == "__main__":
    # print(main(commodity_symbols["Kuld"], "2025-12-12", "2026-12-16"))
    main()
