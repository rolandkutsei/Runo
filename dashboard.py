# ! Project RUNO

# Autorid: Roland Kutsei, Kevin Reinberg

# ? Kasutatud allikad:
# ? https://plotly.com/python/
# ? https://plotly.com/python/reference/index/
# ? Claude AI: https://claude.ai */
# ? https://gemini.google.com/app?hl=en-CA
# ? https://dash.plotly.com/server-backends
# ? https://www.udemy.com/course/interactive-python-dashboards-with-plotly-and-dash/?couponCode=MT261214G3

# ? Tehisaru kasutamine:
# ? go.Layout properties otsimiseks
# ?
from urllib.parse import parse_qs

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

import stock_api as api

# defineerime graafiku dropdown valikuid ja nende väärtusi, selleks, et callback neid kätte saak
graph_options = [
    {"label": "Väärtus ajas", "value": "value"},
    {"label": "Protsentuaalne kõikumine", "value": "percentage"},
]

# loome app dashi serveri
app = Dash(__name__, url_base_pathname="/dash/")

# Loome divi kus sees on plotly
app.layout = html.Div(
    [
        # defineerime dropdown menu
        dcc.Dropdown(
            id="graph-picker", options=graph_options, value="value", searchable=False
        ),
        # location selleks, et saada parse_qs kasutada
        dcc.Location(id="url"),
        # defineeerime graafiku enda
        dcc.Graph(
            id="graph",
            config={"displayModeBar": False, "scrollZoom": True},
            style={"height": "100%"},
        ),
    ]
)


# loome IO, et näidata kasutajale tema valitud dropdown graafiku
@app.callback(
    Output(component_id="graph", component_property="figure"),
    Input(component_id="url", component_property="search"),
    Input(component_id="graph-picker", component_property="value"),
)
def update_graph(search, value):
    # loome muutujad, mis saime url-st parse_qs abil
    params = parse_qs((search or "").lstrip("?"))
    commodity = params.get("commodity", [""])[0]
    stock = params.get("stock", [""])[0]
    start = params.get("start", [""])[0]
    end = params.get("end", [""])[0]
    amount_str = params.get("value", [""])[0]
    # kontrollime kas amount_str saab teisendada floatiks või mitte(oleneb kas see tühi või ei)
    amount = float(amount_str) if amount_str else 0.0
    # Loome layout(markup meenutab CSS, ehks layoudi abil saame kujundada plotly akent ja graafikut)
    layout = go.Layout(
        margin=dict(t=20, b=30, l=50, r=30),  # noqa: C408
        paper_bgcolor="#F8F6F2",
        plot_bgcolor="#F8F6F2",
        hovermode="x unified",
        # kasutajale kuvatav aken graafiku peal hiirega liikumisel
        hoverlabel=dict(  # noqa: C408
            bgcolor="#FDFCFA",
            bordercolor="#E0DBD1",
            font=dict(color="#2D2A26", size=12),  # noqa: C408
        ),
        # info, kujundus mis näidatakse x teljel
        xaxis=dict(  # noqa: C408
            showgrid=False,
            zeroline=False,
            showline=True,
            linewidth=3,
            linecolor="#E0DBD1",
            tickfont=dict(color="#736E65", size=11),  # noqa: C408
            showspikes=True,
            spikedash="solid",
            spikesnap="data",
        ),
        # info, kujundus mis näidatakse y teljel
        yaxis=dict(  # noqa: C408
            showgrid=True,
            gridcolor="#E6E1D8",  # vertical gridline color
            gridwidth=1,
            zeroline=False,
            showline=True,
            linecolor="#E0DBD1",
            linewidth=3,
            tickfont=dict(color="#736E65", size=11),  # noqa: C408
            ticksuffix="%",
        ),
    )
    # kontrollime kas kasutaja sisestas piisavalt infot või mitte, vastasel juhul väljastame tühja  graafiku
    if not (commodity and start and end):
        return go.Figure(data=[], layout=layout)

    # vaatame mis dropdown selection oli valitud ja teeme graafikud selel põhjal
    if value == "percentage":
        # saame kaks vajalikku dataframe-i graafiku x ja y telje jaoks
        df = api.main(api.commodity_symbols[commodity], start, end)[0]
        df_2 = api.main(stock, start, end)[0]
        # defineerime graafikud
        data = [
            go.Scatter(x=df["Date"], y=df["Fluctuation"], mode="lines", name=commodity),
            go.Scatter(x=df_2["Date"], y=df_2["Fluctuation"], mode="lines", name=stock),
        ]
    elif value == "value":
        if amount == 0:
            return go.Figure(data=[], layout=layout)
        # uuendame y telje suffixi, sest see peab näitama arvu ehk rahalist representatsiooni
        layout.yaxis.update(ticksuffix="")
        # saame kaks vajalikku dataframe-i graafiku x ja y telje jaoks
        df = api.get_starting_price_fluctuation(
            api.main(api.commodity_symbols[commodity], start, end)[0], amount
        )
        df_2 = api.get_starting_price_fluctuation(
            api.main(stock, start, end)[0], amount
        )
        # defineerime graafikud
        data = [
            go.Scatter(x=df["Date"], y=df["Close"], mode="lines", name=commodity),
            go.Scatter(x=df_2["Date"], y=df_2["Close"], mode="lines", name=stock),
        ]
        # tagastame plotly graafiku nn figure
    return go.Figure(data=data, layout=layout)
