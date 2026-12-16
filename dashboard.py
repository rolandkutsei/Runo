from urllib.parse import parse_qs

import plotly.graph_objects as go
from dash import Input, Output, dcc, html, Dash

import stock_api as api

app = Dash(__name__, url_base_pathname="/dash/")
app.layout = html.Div(
    [
        dcc.Location(id="url"),
        dcc.Graph(id="graph"),
    ]
)


@app.callback(
    Output(component_id="graph", component_property="figure"),
    Input(component_id="url", component_property="search"),
)
def update_graph(search):
    params = parse_qs((search or "").lstrip("?"))
    commodity = params.get("commodity", [""])[0]
    stock = params.get("stock", [""])[0]
    start = params.get("start", [""])[0]
    end = params.get("end", [""])[0]
    # amount = params.get("amount", [""])[0]
    if not (commodity and start and end):
        return go.Figure()

    df = api.main(api.commodity_symbols[commodity], start, end)[0]
    df_2 = api.main(stock, start, end)[0]
    data = [
        go.Scatter(x=df["Date"], y=df["Fluctuation"], mode="lines"),
        go.Scatter(x=df_2["Date"], y=df_2["Fluctuation"], mode="lines"),
    ]
    layout = go.Layout(
        title="My plot",
        xaxis={"title": "Date"},
        yaxis={"title": "Percentage fluctuation"},
    )
    # app.layout = html.Div(
    #     [dcc.Graph(id="graph", figure={"data": data, "layout": layout})]
    # )
    return go.Figure(data=data, layout=layout)


# if __name__ == "__main__":
#     app.run()
