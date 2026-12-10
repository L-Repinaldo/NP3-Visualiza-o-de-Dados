import dash
from dash import html, dcc, callback, Input, Output

import plotly.graph_objects as go

from ..utils import load_data, filter_data
from ..utils.charts import (
    PRODUCT_PT,
    ACCENT,
    TEXT_SECONDARY,
    empty_figure,
    format_currency,
    format_int,
    style_figure,
)


dash.register_page(
    __name__,
    path="/products",
    name="Produtos",
)


def layout():
    df = load_data()

    products = sorted(
        df["coffee_name"].dropna().unique()
    )

    start_date = df["Date"].min().date()
    end_date = df["Date"].max().date()

    return html.Main(
        className="page products-page",
        children=[
            html.Div(
                className="page-header",
                children=[
                    html.H1("Produtos"),
                    html.P(
                        "Analise o volume de vendas e o faturamento por tipo de bebida."
                    ),
                ],
            ),

            html.Section(
                className="filters",
                children=[
                    html.Div(
                        className="filter",
                        children=[
                            html.Label("Período"),
                            dcc.DatePickerRange(
                                id="products-date-range",
                                start_date=start_date,
                                end_date=end_date,
                                min_date_allowed=start_date,
                                max_date_allowed=end_date,
                                display_format="DD/MM/YYYY",
                            ),
                        ],
                    ),

                    html.Div(
                        className="filter",
                        children=[
                            html.Label("Produtos"),
                            dcc.Dropdown(
                                id="products-product",
                                options=[
                                    {
                                        "label": PRODUCT_PT.get(product, product),
                                        "value": product,
                                    }
                                    for product in products
                                ],
                                value=None,
                                multi=True,
                                placeholder="Todos os produtos",
                                clearable=True,
                            ),
                        ],
                    ),
                ],
            ),

            html.Section(
                className="charts",
                children=[
                    html.Div(
                        className="chart-card",
                        children=[
                            html.H2("Vendas por tipo de bebida"),
                            dcc.Graph(
                                id="products-sales-chart",
                                figure={},
                            ),
                        ],
                    ),

                    html.Div(
                        className="chart-card",
                        children=[
                            html.H2("Faturamento por bebida"),
                            dcc.Graph(
                                id="products-revenue-chart",
                                figure={},
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

@callback(
    Output("products-sales-chart", "figure"),
    Output("products-revenue-chart", "figure"),
    Input("products-date-range", "start_date"),
    Input("products-date-range", "end_date"),
    Input("products-product", "value"),
)
def update_products_charts(
    start_date,
    end_date,
    selected_products,):
    df = load_data()

    filtered_df = filter_data(
        df=df,
        start_date=start_date,
        end_date=end_date,
        products=selected_products,
        columns=["Date", "coffee_name", "money"],
    )

    if filtered_df.empty:
        return empty_figure(), empty_figure()

    # ---------- Agregação por produto ----------
    by_product = (
        filtered_df
        .groupby("coffee_name")["money"]
        .agg(sales="count", revenue="sum", avg_price="mean")
        .reset_index()
    )
    by_product["coffee_name"] = (
        by_product["coffee_name"].map(PRODUCT_PT).fillna(by_product["coffee_name"])
    )
    by_product["sales_share"] = by_product["sales"] / by_product["sales"].sum()
    by_product["revenue_share"] = (
        by_product["revenue"] / by_product["revenue"].sum()
    )

    # Altura cresce com o número de produtos, para as barras não ficarem
    # grossas quando há poucos produtos selecionados
    height = max(260, 48 * len(by_product) + 60)

    # ---------- Gráfico 1: quantidade de vendas por produto ----------
    sales_sorted = by_product.sort_values("sales")

    fig_sales = go.Figure(
        go.Bar(
            x=sales_sorted["sales"],
            y=sales_sorted["coffee_name"],
            orientation="h",
            marker=dict(color=ACCENT, cornerradius=4),
            text=[
                f"{format_int(s)}  ·  {share:.0%}"
                for s, share in zip(
                    sales_sorted["sales"], sales_sorted["sales_share"]
                )
            ],
            textposition="outside",
            textfont=dict(color=TEXT_SECONDARY),
            cliponaxis=False,
            customdata=sales_sorted[["sales_share"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Vendas: %{x}<br>"
                "Participação: %{customdata[0]:.1%}"
                "<extra></extra>"
            ),
        )
    )
    fig_sales.update_xaxes(title_text="Quantidade de vendas", showgrid=True)
    style_figure(fig_sales, height=height)
    fig_sales.update_layout(margin=dict(r=90))

    # ---------- Gráfico 2: faturamento por produto ----------
    revenue_sorted = by_product.sort_values("revenue")

    fig_revenue = go.Figure(
        go.Bar(
            x=revenue_sorted["revenue"],
            y=revenue_sorted["coffee_name"],
            orientation="h",
            marker=dict(color=ACCENT, cornerradius=4),
            text=[
                f"{format_currency(r)}  ·  {share:.0%}"
                for r, share in zip(
                    revenue_sorted["revenue"], revenue_sorted["revenue_share"]
                )
            ],
            textposition="outside",
            textfont=dict(color=TEXT_SECONDARY),
            cliponaxis=False,
            customdata=revenue_sorted[["revenue_share", "avg_price", "sales"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Faturamento: %{x:,.2f}<br>"
                "Participação: %{customdata[0]:.1%}<br>"
                "Preço médio: %{customdata[1]:,.2f}<br>"
                "Vendas: %{customdata[2]}"
                "<extra></extra>"
            ),
        )
    )
    fig_revenue.update_xaxes(title_text="Faturamento", showgrid=True)
    style_figure(fig_revenue, height=height)
    fig_revenue.update_layout(margin=dict(r=130))

    return fig_sales, fig_revenue