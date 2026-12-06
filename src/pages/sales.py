import dash
from dash import html, dcc, callback, Input, Output

from ..utils import load_data, filter_data


dash.register_page(
    __name__,
    path="/sales",
    name="Sales",
)


def layout():
    df = load_data()

    products = sorted(
        df["coffee_name"].dropna().unique()
    )

    start_date = df["Date"].min().date()
    end_date = df["Date"].max().date()

    return html.Main(
        className="page sales-page",
        children=[
            html.Div(
                className="page-header",
                children=[
                    html.H1("Sales Analysis"),
                    html.P(
                        "Explore sales performance over time."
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
                                id="sales-date-range",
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
                                id="sales-product",
                                options=[
                                    {
                                        "label": product,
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
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Revenue Trends Over Time"),
                            html.P(
                                "Daily revenue and sales evolution."
                            ),
                        ],
                    ),
                    dcc.Graph(
                        id="sales-revenue-chart",
                        figure={},
                    ),
                ],
            ),

            html.Section(
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Sales by Hour of Day"),
                            html.P(
                                "Identify peak business hours."
                            ),
                        ],
                    ),
                    dcc.Graph(
                        id="sales-hour-chart",
                        figure={},
                    ),
                ],
            ),

            html.Section(
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Sales by Time of Day"),
                            html.P(
                                "Compare morning, afternoon, and night."
                            ),
                        ],
                    ),
                    dcc.Graph(
                        id="sales-time-of-day-chart",
                        figure={},
                    ),
                ],
            ),

            html.Section(
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Sales by Weekday & Month"),
                            html.P(
                                "Explore weekly and seasonal demand patterns."
                            ),
                        ],
                    ),
                    dcc.Graph(
                        id="sales-weekday-month-chart",
                        figure={},
                    ),
                ],
            ),

            html.Section(
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Payment Method Breakdown"),
                            html.P(
                                "Compare cash and card usage."
                            ),
                        ],
                    ),
                    dcc.Graph(
                        id="sales-payment-chart",
                        figure={},
                    ),
                ],
            ),
        ],
    )


@callback(
    Output("sales-hour-chart", "figure"),
    Output("sales-time-of-day-chart", "figure"),
    Output("sales-weekday-month-chart", "figure"),
    Output("sales-payment-chart", "figure"),
    Input("sales-date-range", "start_date"),
    Input("sales-date-range", "end_date"),
    Input("sales-product", "value"),
)
def update_sales_breakdown(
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
        columns=[
            "Date",
            "Time",
            "coffee_name",
            "money",
            "Time_of_Day",
            "Weekday",
            "Weekdaysort",
            "Month_name",
            "Monthsort",
            "cash_type",
        ],
    )

    # Gráfico 1: vendas por hora do dia
    # TODO: agregar filtered_df por hora e construir fig_hour

    # Gráfico 2: vendas por período do dia
    # TODO: agregar filtered_df por Time_of_Day e construir fig_time_of_day

    # Gráfico 3: vendas por dia da semana e mês
    # TODO: agregar filtered_df por Weekday e Month_name
    # TODO: considerar Weekdaysort e Monthsort para ordenar os eixos
    # TODO: construir fig_weekday_month

    # Gráfico 4: distribuição por forma de pagamento
    # TODO: agregar filtered_df por cash_type e construir fig_payment

    return (
        fig_hour,
        fig_time_of_day,
        fig_weekday_month,
        fig_payment,
    )