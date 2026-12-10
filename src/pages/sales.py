import dash
from dash import html, dcc, callback, Input, Output

import plotly.graph_objects as go

from ..utils import load_data, filter_data
from ..utils.charts import (
    PRODUCT_PT,
    ACCENT,
    ACCENT_SOFT,
    CATEGORICAL,
    MONTH_PT,
    PAYMENT_CASH,
    PAYMENT_PT,
    SEQUENTIAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TIME_OF_DAY_PT,
    WEEKDAY_PT,
    empty_figure,
    format_int,
    style_figure,
)


dash.register_page(
    __name__,
    path="/sales",
    name="Vendas",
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
                    html.H1("Análise de Vendas"),
                    html.P(
                        "Explore o desempenho das vendas ao longo do tempo."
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
                className="sales-chart-section",
                children=[
                    html.Div(
                        className="section-header",
                        children=[
                            html.H2("Faturamento ao longo do tempo"),
                            html.P(
                                "Faturamento mensal por produto."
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
                            html.H2("Vendas por hora do dia"),
                            html.P(
                                "Identifique os horários de pico."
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
                            html.H2("Vendas por período do dia"),
                            html.P(
                                "Compare manhã, tarde e noite."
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
                            html.H2("Vendas por dia da semana e mês"),
                            html.P(
                                "Explore os padrões de demanda semanais e sazonais."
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
                            html.H2("Formas de pagamento"),
                            html.P(
                                "Compare o uso de dinheiro e cartão."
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
    Output("sales-revenue-chart", "figure"),
    Input("sales-date-range", "start_date"),
    Input("sales-date-range", "end_date"),
    Input("sales-product", "value"),
)
def update_sales_revenue(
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

    if filtered_df.empty:
        return empty_figure(height=420)

    # Cada produto mantém sempre a mesma cor, mesmo quando o filtro muda
    all_products = sorted(df["coffee_name"].dropna().unique())
    product_color = {
        product: CATEGORICAL[i % len(CATEGORICAL)]
        for i, product in enumerate(all_products)
    }

    # Faturamento mensal empilhado por produto
    monthly = (
        filtered_df
        .assign(month=filtered_df["Date"].dt.to_period("M").dt.to_timestamp())
        .groupby(["month", "coffee_name"])["money"]
        .agg(revenue="sum", sales="count")
        .reset_index()
    )
    totals = monthly.groupby("month")["revenue"].sum()

    # Produtos com maior faturamento ficam na base da pilha
    product_order = (
        monthly.groupby("coffee_name")["revenue"].sum()
        .sort_values(ascending=False)
        .index
    )

    fig = go.Figure()
    for product in product_order:
        data = monthly[monthly["coffee_name"] == product]
        fig.add_trace(
            go.Bar(
                x=data["month"],
                y=data["revenue"],
                name=PRODUCT_PT.get(product, product),
                marker=dict(
                    color=product_color[product],
                    line=dict(color="#101512", width=1),
                ),
                customdata=data[["sales"]],
                hovertemplate=(
                    f"<b>{PRODUCT_PT.get(product, product)}</b><br>"
                    "Faturamento: %{y:,.2f}<br>"
                    "Vendas: %{customdata[0]}"
                    "<extra></extra>"
                ),
            )
        )

    # Total do mês acima de cada pilha
    fig.add_trace(
        go.Scatter(
            x=totals.index,
            y=totals.values,
            mode="text",
            text=[f"{v / 1000:,.1f}k".replace(".", ",") for v in totals.values],
            textposition="top center",
            textfont=dict(color=TEXT_MUTED, size=11),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    fig.update_layout(barmode="stack", bargap=0.2)
    fig.update_xaxes(
        tickmode="array",
        tickvals=totals.index,
        ticktext=[
            f"{list(MONTH_PT.values())[m.month - 1]}/{m:%y}" for m in totals.index
        ],
        title_text="Mês",
    )
    fig.update_yaxes(title_text="Faturamento")
    style_figure(fig, height=440)
    fig.update_layout(margin=dict(t=64))

    return fig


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
            "hour_of_day",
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

    if filtered_df.empty:
        return (
            empty_figure(),
            empty_figure(),
            empty_figure(height=380),
            empty_figure(),
        )

    # ---------- Gráfico 1: vendas por hora do dia ----------
    by_hour = (
        filtered_df
        .groupby("hour_of_day")["money"]
        .agg(sales="count", revenue="sum")
        .reindex(range(6, 23), fill_value=0)   # loja abre 6h e fecha 22h
        .rename_axis("hour")
        .reset_index()
    )
    peak_hour = by_hour.loc[by_hour["sales"].idxmax(), "hour"]

    fig_hour = go.Figure(
        go.Bar(
            x=by_hour["hour"],
            y=by_hour["sales"],
            # Destaca o horário de pico; os demais ficam na cor de apoio
            marker=dict(
                color=[
                    ACCENT if h == peak_hour else ACCENT_SOFT
                    for h in by_hour["hour"]
                ],
                cornerradius=4,
            ),
            customdata=by_hour[["revenue"]],
            hovertemplate=(
                "<b>%{x}h</b><br>"
                "Vendas: %{y}<br>"
                "Faturamento: %{customdata[0]:,.2f}"
                "<extra></extra>"
            ),
        )
    )
    fig_hour.add_annotation(
        x=peak_hour,
        y=by_hour["sales"].max(),
        text=f"Pico: {peak_hour}h",
        showarrow=False,
        yshift=14,
        font=dict(color=TEXT_PRIMARY, size=12),
    )
    fig_hour.update_xaxes(
        title_text="Hora do dia",
        tickmode="linear",
        dtick=1,
        ticksuffix="h",
    )
    fig_hour.update_yaxes(title_text="Quantidade de vendas")
    style_figure(fig_hour)
    fig_hour.update_layout(margin=dict(t=32))

    # ---------- Gráfico 2: vendas por período do dia ----------
    period_order = ["Morning", "Afternoon", "Night"]
    by_period = (
        filtered_df
        .groupby("Time_of_Day")["money"]
        .agg(sales="count", revenue="sum")
        .reindex(period_order, fill_value=0)
        .reset_index()
    )
    by_period["label"] = by_period["Time_of_Day"].map(TIME_OF_DAY_PT)
    by_period["share"] = by_period["sales"] / by_period["sales"].sum()
    by_period["avg_ticket"] = (
        by_period["revenue"] / by_period["sales"].where(by_period["sales"] > 0)
    ).fillna(0)

    fig_time_of_day = go.Figure(
        go.Bar(
            x=by_period["label"],
            y=by_period["sales"],
            marker=dict(color=ACCENT, cornerradius=4),
            text=[f"{s:.0%}" for s in by_period["share"]],
            textposition="outside",
            textfont=dict(color=TEXT_SECONDARY),
            cliponaxis=False,
            width=0.5,
            customdata=by_period[["revenue", "avg_ticket", "share"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Vendas: %{y} (%{customdata[2]:.1%})<br>"
                "Faturamento: %{customdata[0]:,.2f}<br>"
                "Ticket médio: %{customdata[1]:,.2f}"
                "<extra></extra>"
            ),
        )
    )
    fig_time_of_day.update_xaxes(title_text="Período do dia")
    fig_time_of_day.update_yaxes(title_text="Quantidade de vendas")
    style_figure(fig_time_of_day)
    fig_time_of_day.update_layout(margin=dict(t=32))

    # ---------- Gráfico 3: heatmap dia da semana x mês ----------
    heat = (
        filtered_df
        .groupby(["Weekdaysort", "Weekday", "Monthsort", "Month_name"])
        .size()
        .reset_index(name="sales")
    )
    matrix = (
        heat
        .pivot_table(
            index=["Weekdaysort", "Weekday"],
            columns=["Monthsort", "Month_name"],
            values="sales",
            fill_value=0,
        )
        .sort_index(axis=0)   # Seg -> Dom
        .sort_index(axis=1)   # Jan -> Dez
    )
    weekdays = [WEEKDAY_PT.get(w, w) for _, w in matrix.index]
    months = [MONTH_PT.get(m, m) for _, m in matrix.columns]

    fig_weekday_month = go.Figure(
        go.Heatmap(
            z=matrix.values,
            x=months,
            y=weekdays,
            colorscale=SEQUENTIAL,
            xgap=2,
            ygap=2,
            text=matrix.values,
            texttemplate="%{text}",
            textfont=dict(size=11),
            colorbar=dict(
                title=dict(text="Vendas", font=dict(color=TEXT_MUTED)),
                tickfont=dict(color=TEXT_MUTED),
                outlinewidth=0,
                thickness=12,
            ),
            hovertemplate=(
                "<b>%{y} · %{x}</b><br>"
                "Vendas: %{z}"
                "<extra></extra>"
            ),
        )
    )
    fig_weekday_month.update_yaxes(autorange="reversed", showgrid=False)
    style_figure(fig_weekday_month, height=380)

    # ---------- Gráfico 4: forma de pagamento ----------
    by_payment = (
        filtered_df
        .groupby("cash_type")["money"]
        .agg(sales="count", revenue="sum")
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    by_payment["label"] = (
        by_payment["cash_type"].map(PAYMENT_PT).fillna(by_payment["cash_type"])
    )
    payment_colors = {"card": ACCENT, "cash": PAYMENT_CASH}

    fig_payment = go.Figure(
        go.Pie(
            labels=by_payment["label"],
            values=by_payment["sales"],
            hole=0.62,
            sort=False,
            marker=dict(
                colors=[
                    payment_colors.get(c, TEXT_MUTED)
                    for c in by_payment["cash_type"]
                ],
                line=dict(color="#101512", width=2),
            ),
            textinfo="label+percent",
            textfont=dict(color="#101512", size=13),
            customdata=by_payment[["revenue"]],
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Vendas: %{value} (%{percent})<br>"
                "Faturamento: %{customdata[0]:,.2f}"
                "<extra></extra>"
            ),
        )
    )
    fig_payment.add_annotation(
        text=(
            f"<b>{format_int(int(by_payment['sales'].sum()))}</b>"
            "<br><span style='font-size:12px'>vendas</span>"
        ),
        x=0.5, y=0.5, xref="paper", yref="paper",
        showarrow=False,
        font=dict(size=22, color=TEXT_PRIMARY),
    )
    style_figure(fig_payment)
    fig_payment.update_layout(showlegend=True)

    # Nesta base todas as vendas foram no cartão: deixa isso explícito
    if len(by_payment) == 1:
        fig_payment.add_annotation(
            text=(
                f"Todas as vendas do período foram pagas com "
                f"{by_payment['label'].iloc[0].lower()}."
            ),
            x=0, y=-0.08, xref="paper", yref="paper",
            xanchor="left", showarrow=False,
            font=dict(size=12, color=TEXT_MUTED),
        )
        fig_payment.update_layout(margin=dict(b=40))

    return (
        fig_hour,
        fig_time_of_day,
        fig_weekday_month,
        fig_payment,
    )