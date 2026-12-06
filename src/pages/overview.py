import dash
from dash import html, dcc, callback, Input, Output

from ..utils import load_data, filter_data


dash.register_page(__name__, path="/", name="Overview")


def layout():

    df = load_data()


    products = sorted( df["coffee_name"].dropna().unique() )
    
    return html.Main(
        className="page overview-page",
        children=[
            html.Div(
                className="page-header",
                children=[
                    html.H1("Overview"),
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
                                        "label": product,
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

    filtered_df = filter_data(
        df=df,
        start_date=start_date,
        end_date=end_date,
        products=selected_products,
        columns=["Date", "coffee_name", "money"],
    )

    # Calcular os indicadores a partir de filtered_df
    # Construir a figura do gráfico a partir de filtered_df

    return (
        ...,  # Faturamento
        ...,  # Quantidade de vendas
        ...,  # Ticket médio
        ...,  # Produtos distintos
        ...,  # Figura do gráfico
    ) 