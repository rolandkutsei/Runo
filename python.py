import pandas as pd
import yfinance as yf


def get_df(stock: str, interv: str, s: str, e: str, timeo: int = 10) -> pd.DataFrame:
    df = yf.Ticker(stock)
    return df.history(interval=interv, start=s, end=e, timeout=timeo) #võtab yahoost andmed ja loob algandmed



def get_sorted_df(dataframe: get_df) -> pd.DataFrame:
    sorted_df = dataframe.reset_index()[["Date", "Close"]]
    sorted_df["Date"] = sorted_df["Date"].dt.strftime("%Y-%m-%d")       #teeb algandmed puhtaks jättes kujule
    sorted_df["Close"] = [round(value) for value in sorted_df["Close"]] # kuupäev (yyy-mm-dd) ja closing price

    return sorted_df


def get_fluctuation(dataframe: get_sorted_df) -> list[float]: # arvutame aktsia hinna suhtelise muutuse
    starting_price = dataframe["Close"].iloc[0] 			  # võrreldes esimese päevaga
    fluctuations = []

    for price in dataframe["Close"]:
        percentage = ((price - starting_price) / starting_price) * 100
        fluctuations.append(round(percentage, 3))

    return fluctuations # siit saame punktid graafiku jaoks


def add_fluctuations_to_df(fluctuations: get_fluctuation, df: get_sorted_df) -> None:
    df["Fluctuation"] = fluctuations # arvutatud muutuste lisamine olemasolevasse tabelisse


def get_highest_price_info(df: get_sorted_df) -> tuple:
    percentage = max(df["Fluctuation"])
    percentage_i = df.index[df["Fluctuation"] == percentage].tolist()
    date = df["Date"].iloc[percentage_i[-1]]
    price = int(df["Close"].iloc[percentage_i[-1]])
    return (date, price, percentage_i[-1], percentage) # leiame  kõrgeima piigi


def get_lowest_price_info(df: get_sorted_df) -> tuple:
    percentage = min(df["Fluctuation"])
    percentage_i = df.index[df["Fluctuation"] == percentage].tolist()
    date = df["Date"].iloc[percentage_i[-1]]
    price = int(df["Close"].iloc[percentage_i[-1]])
    return (date, price, percentage_i[-1], percentage) # leiame põhja


def main() -> tuple:
    data = get_df("AAPL", "1d", "2020-01-01", "2026-12-12", 10)
    sorted_data = get_sorted_df(data) # kuidas se? pandas?
    fluctuations = get_fluctuation(sorted_data)
    add_fluctuations_to_df(fluctuations, sorted_data)
    highest_info = get_highest_price_info(sorted_data)
    lowest_info = get_lowest_price_info(sorted_data) 

    return (sorted_data, highest_info, lowest_info)


if __name__ == "__main__":
    print(main())