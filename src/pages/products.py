import dash
from dash import html, dcc, callback, Input, Output

from ..utils import load_data, filter_data


dash.register_page(
    __name__,
    path="/products",
    name="Products",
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
                    html.H1("Products"),
                    html.P(
                        "Analyze sales volume and revenue by coffee type."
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
                className="charts",
                children=[
                    html.Div(
                        className="chart-card",
                        children=[
                            html.H2("Sales by Coffee Type"),
                            dcc.Graph(
                                id="products-sales-chart",
                                figure={},
                            ),
                        ],
                    ),

                    html.Div(
                        className="chart-card",
                        children=[
                            html.H2("Drinks Revenue"),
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

    # Agregar os dados por coffee_name
    # Construir fig_sales e fig_revenue

    return fig_sales, fig_revenue