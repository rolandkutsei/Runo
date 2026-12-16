#!/home/<ut_kasutajanimi>/.venv/bin/python3

import json
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs

sys.path.insert(0, str(Path.home() / "backend"))
from arvutused import main as arvuta_df


def saada_json(andmed: dict, staatus: str = "200 OK") -> None:
    print(f"Status: {staatus}")
    print("Content-Type: application/json; charset=utf-8")
    print()  # Kohustuslik tühi rida päiste ja sisu vahel
    print(json.dumps(andmed, ensure_ascii=False))


def main() -> None:
    params = parse_qs(os.environ.get("QUERY_STRING", ""))
    investment = params.get("investment", [""])[0]
    start = params.get("start", [""])[0]
    end = params.get("end", [""])[0]
    total_str = params.get("total", ["0"])[0]

    if not (investment and start and end and total_str):
        saada_json({"viga": "Puuduvad sisendparameetrid"}, "400 Bad Request")
        return

    total = float(total_str)
    df, highest_info, lowest_info = arvuta_df(investment, start, end, total)

    if df.empty:
        saada_json({"viga": "Andmeid ei leitud"}, "404 Not Found")
        return

    kogumuutus_pct = float(df["Fluctuation"].iloc[-1])
    loppvaartus = round(total * (1 + kogumuutus_pct / 100), 2)
    muutus_eur = round(loppvaartus - total, 2)

    saada_json({
        "investeeritud": f"{total:.2f} €",
        "endvaartus": f"{loppvaartus:.2f} €",
        "muutus": f"{muutus_eur:+.2f} € ({kogumuutus_pct:+.2f}%)",
        "tabel_html": df.to_html(),
    })


if __name__ == "__main__":
    main()