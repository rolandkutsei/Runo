from urllib.parse import parse_qs

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

import stock_api as api

graph_options = [
    {"label": "Väärtus ajas", "value": "value"},
    {"label": "Protsentuaalne kõikumine", "value": "percentage"},
]

app = Dash(__name__, url_base_pathname="/dash/")
app.layout = html.Div(
    [
        dcc.Dropdown(
            id="graph-picker", options=graph_options, value="value", searchable=False
        ),
        dcc.Location(id="url"),
        dcc.Graph(
            id="graph",
            config={"displayModeBar": False, "scrollZoom": True},
            style={"height": "100%"},
        ),
    ]
)


@app.callback(
    Output(component_id="graph", component_property="figure"),
    Input(component_id="url", component_property="search"),
    Input(component_id="graph-picker", component_property="value"),
)
def update_graph(search, value):
    params = parse_qs((search or "").lstrip("?"))
    commodity = params.get("commodity", [""])[0]
    stock = params.get("stock", [""])[0]
    start = params.get("start", [""])[0]
    end = params.get("end", [""])[0]
    amount_str = params.get("value", [""])[0]
    print(amount_str)
    print(params)
    amount = float(amount_str) if amount_str else 0.0
    # if not (commodity and start and end):
    #     return go.Figure()
    layout = go.Layout(
        # title="My plot",
        margin=dict(t=20, b=30, l=50, r=30),  # noqa: C408
        paper_bgcolor="#F8F6F2",
        plot_bgcolor="#F8F6F2",
        hovermode="x unified",
        hoverlabel=dict(  # noqa: C408
            bgcolor="#FDFCFA",
            bordercolor="#E0DBD1",
            font=dict(color="#2D2A26", size=12),  # noqa: C408
        ),
        # xaxis={"title": "Date"},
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
        # yaxis={"title": "Percentage fluctuation"},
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
            # showspikes=True,
            # spikedash="solid",
            # spikesnap="data",
        ),
    )
    if not (commodity and start and end):
        # dummy_data = go.Scatter(x=[], y=[], mode="lines")
        # return go.Figure(data=dummy_data, layout=layout)
        return go.Figure(data=[], layout=layout)

    if value == "percentage":
        df = api.main(api.commodity_symbols[commodity], start, end)[0]
        df_2 = api.main(stock, start, end)[0]
        data = [
            go.Scatter(x=df["Date"], y=df["Fluctuation"], mode="lines", name=commodity),
            go.Scatter(x=df_2["Date"], y=df_2["Fluctuation"], mode="lines", name=stock),
        ]
    elif value == "value":
        if amount == 0:
            return go.Figure(data=[], layout=layout)
        layout.yaxis.update(ticksuffix="")
        df = api.get_starting_price_fluctuation(
            api.main(api.commodity_symbols[commodity], start, end)[0], amount
        )
        df_2 = api.get_starting_price_fluctuation(
            api.main(stock, start, end)[0], amount
        )
        data = [
            go.Scatter(x=df["Date"], y=df["Close"], mode="lines", name=commodity),
            go.Scatter(x=df_2["Date"], y=df_2["Close"], mode="lines", name=stock),
        ]
    # app.layout = html.Div(
    #     [dcc.Graph(id="graph", figure={"data": data, "layout": layout})]
    # )
    return go.Figure(data=data, layout=layout)


# if __name__ == "__main__":
#     app.run()
