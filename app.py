from flask import Flask, render_template, request
from arvutused import main as arvuta_df

app = Flask(__name__)


@app.route("/")
def avaleht():
    investment = request.args.get("investment", "")
    start = request.args.get("start", "")
    end = request.args.get("end", "")
    total = request.args.get("total", "")

    tulemus = None
    if investment and start and end and total:
        total_float = float(total)
        df, highest_info, lowest_info = arvuta_df(investment, start, end, total_float)

        tulemus = {
            "investment": investment,
            "start": start,
            "end": end,
            "total": total,
            "investeeritud": "",
            "endvaartus": "",
            "muutus": "",
        }

        if not df.empty:
            kogumuutus_pct = df["Fluctuation"].iloc[-1]
            endvaartus = round(total_float * (1 + kogumuutus_pct / 100), 2)
            muutus_eur = round(endvaartus - total_float, 2)

            tulemus["investeeritud"] = f"{total_float:.2f} €"
            tulemus["endvaartus"] = f"{endvaartus:.2f} €"
            tulemus["muutus"] = f"{muutus_eur:+.2f} € ({kogumuutus_pct:+.2f}%)"

    return render_template("index.html", tulemus=tulemus)


@app.route("/graafik")
def graafik():
    investment = request.args.get("investment")
    start = request.args.get("start")
    end = request.args.get("end")
    total = request.args.get("total")

    if not (investment and start and end and total):
        return ""

    df, highest_info, lowest_info = arvuta_df(investment, start, end, float(total))

    # Siin läheb df (koos Value veeruga) graafikufunktsiooni:
    # return loo_graafik_html(df, highest_info, lowest_info)
    return df.to_html()


if __name__ == "__main__":
    app.run(debug=True)