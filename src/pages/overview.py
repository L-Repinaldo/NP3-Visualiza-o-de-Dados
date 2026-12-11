import dash
from dash import html, dcc, callback, Input, Output

import plotly.graph_objects as go

from ..utils import load_data, filter_data
from ..utils.charts import (
    PRODUCT_PT,
    ACCENT,
    ACCENT_SOFT,
    empty_figure,
    format_currency,
    format_int,
    style_figure,
)


dash.register_page(__name__, path="/", name="Visão Geral")


def layout():

    df = load_data()


    products = sorted( df["coffee_name"].dropna().unique() )

    start_date = df["Date"].min().date()
    end_date = df["Date"].max().date()
    
    
    return html.Main(
        className="page overview-page",
        children=[
            html.Div(
                className="page-header",
                children=[
                    html.H1("Visão Geral"),
                    html.P("Visão geral do desempenho das vendas"),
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
                                id="overview-date-range",
                                start_date=start_date,
                                end_date=end_date,
                                min_date_allowed=start_date,
                                max_date_allowed=end_date,
                                start_date_placeholder_text="Data inicial",
                                end_date_placeholder_text="Data final",
                                display_format="DD/MM/YYYY",
                            ),
                        ],
                    ),
                    html.Div(
                        className="filter",
                        children=[
                            html.Label("Produto"),
                            dcc.Dropdown(
                                id="overview-product",
                                options=[
                                    {
                                        "label": PRODUCT_PT.get(product, product),
                                        "value": product
                                    }
                                    for product in products
                                ], 
                                value=None,
                                placeholder="Todos os produtos",
                                clearable=True,
                            ),
                        ],
                    ),
                ],
            ),

            html.Section(
                className="overview-kpis",
                children=[
                    html.Div(
                        className="kpi-card",
                        children=[
                            html.H3("Faturamento"),
                            html.P(id="overview-revenue", children="—"),
                        ],
                    ),
                    html.Div(
                        className="kpi-card",
                        children=[
                            html.H3("Vendas"),
                            html.P(id="overview-sales-count", children="—"),
                        ],
                    ),
                    html.Div(
                        className="kpi-card",
                        children=[
                            html.H3("Ticket médio"),
                            html.P(id="overview-average-ticket", children="—"),
                        ],
                    ),
                    html.Div(
                        className="kpi-card",
                        children=[
                            html.H3("Produtos vendidos"),
                            html.P(id="overview-products-count", children="—"),
                        ],
                    ),
                ],
            ),

            html.Section(
                className="overview-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Faturamento ao longo do tempo"),
                            html.P("Evolução das vendas no período selecionado"),
                        ],
                    ),
                    dcc.Graph(
                        id="overview-sales-chart",
                        figure={},  
                    ),
                ],
            ),
        ],
    )

@callback(
    Output("overview-revenue", "children"),
    Output("overview-sales-count", "children"),
    Output("overview-average-ticket", "children"),
    Output("overview-products-count", "children"),
    Output("overview-sales-chart", "figure"),
    Input("overview-date-range", "start_date"),
    Input("overview-date-range", "end_date"),
    Input("overview-product", "value"),
)
def update_overview(
    start_date,
    end_date,
    selected_products,
):
    df = load_data()

    # O dropdown desta página é de seleção única: filter_data espera lista
    if isinstance(selected_products, str):
        selected_products = [selected_products]

    filtered_df = filter_data(
        df=df,
        start_date=start_date,
        end_date=end_date,
        products=selected_products,
        columns=["Date", "coffee_name", "money"],
    )

    if filtered_df.empty:
        return "—", "0", "—", "0", empty_figure(height=380)

    # ---------- Indicadores ----------
    revenue = filtered_df["money"].sum()
    sales_count = len(filtered_df)
    average_ticket = revenue / sales_count
    products_count = filtered_df["coffee_name"].nunique()

    # ---------- Gráfico: faturamento diário + média móvel de 7 dias ----------
    daily = (
        filtered_df
        .groupby(filtered_df["Date"].dt.normalize())["money"]
        .agg(revenue="sum", sales="count")
        .asfreq("D", fill_value=0)   # dias sem venda aparecem como zero
        .reset_index()
    )
    daily["rolling"] = daily["revenue"].rolling(7, min_periods=1).mean()

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=daily["Date"],
            y=daily["revenue"],
            name="Faturamento diário",
            marker=dict(color=ACCENT_SOFT, line=dict(width=0)),
            customdata=daily[["sales"]],
            hovertemplate=(
                "<b>%{x|%d/%m/%Y}</b><br>"
                "Faturamento: %{y:,.2f}<br>"
                "Vendas: %{customdata[0]}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=daily["Date"],
            y=daily["rolling"],
            name="Média móvel (7 dias)",
            mode="lines",
            line=dict(color=ACCENT, width=2.5, shape="spline"),
            hovertemplate="Média 7 dias: %{y:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(hovermode="x unified", bargap=0.1)
    fig.update_yaxes(title_text="Faturamento")
    fig.update_xaxes(
        rangeslider=dict(visible=True, thickness=0.06, bgcolor="#171d19"),
        rangeselector=dict(
            buttons=[
                dict(count=1, label="1M", step="month", stepmode="backward"),
                dict(count=3, label="3M", step="month", stepmode="backward"),
                dict(count=6, label="6M", step="month", stepmode="backward"),
                dict(step="all", label="Tudo"),
            ],
            bgcolor="#171d19",
            activecolor="#29332c",
            bordercolor="#29332c",
            borderwidth=1,
            font=dict(color="#aeb8ae"),
            x=1, xanchor="right", y=1.02, yanchor="bottom",
        ),
    )

    style_figure(fig, height=420)
    fig.update_layout(margin=dict(t=48))  # espaço para legenda e botões

    return (
        format_currency(revenue),
        format_int(sales_count),
        format_currency(average_ticket),
        format_int(products_count),
        fig,
    )