"""Estilo compartilhado dos gráficos (Plotly) do dashboard.

Todas as figuras passam por `style_figure`, para manter a mesma
tipografia, cores e grid em todas as páginas, alinhadas ao tema escuro
definido em src/assets/style.css.
"""

import plotly.graph_objects as go


# Paleta alinhada ao CSS
TEXT_PRIMARY = "#e1e4da"
TEXT_SECONDARY = "#aeb8ae"
TEXT_MUTED = "#849084"
GRID = "#29332c"
SURFACE = "#171d19"

ACCENT = "#b8f36b"        # cor principal (série única)
ACCENT_SOFT = "#5f7d3a"   # mesma matiz, mais escura (série de apoio)

# Paleta categórica (uma cor fixa por produto), ajustada para fundo escuro
# e validada para daltonismo entre cores vizinhas
CATEGORICAL = [
    "#338ced",  # azul
    "#e76624",  # laranja
    "#00a888",  # verde-água
    "#d28e05",  # amarelo
    "#e24d8b",  # magenta
    "#0aac23",  # verde
    "#9887ef",  # violeta
    "#eb6263",  # vermelho
]

PAYMENT_CASH = "#e76624"

# Escala sequencial de uma só matiz (escuro -> claro) para heatmaps
SEQUENTIAL = [
    [0.0, "#1f2a1c"],
    [0.35, "#3f5a2a"],
    [0.7, "#7fae45"],
    [1.0, "#c9f78f"],
]

FONT_FAMILY = "Inter, 'Segoe UI', Arial, sans-serif"

MONTH_PT = {
    "Jan": "Jan", "Feb": "Fev", "Mar": "Mar", "Apr": "Abr",
    "May": "Mai", "Jun": "Jun", "Jul": "Jul", "Aug": "Ago",
    "Sep": "Set", "Oct": "Out", "Nov": "Nov", "Dec": "Dez",
}

WEEKDAY_PT = {
    "Mon": "Seg", "Tue": "Ter", "Wed": "Qua", "Thu": "Qui",
    "Fri": "Sex", "Sat": "Sáb", "Sun": "Dom",
}

TIME_OF_DAY_PT = {
    "Morning": "Manhã",
    "Afternoon": "Tarde",
    "Night": "Noite",
}

# Nomes das bebidas em português (apenas para exibição; o filtro
# continua usando os valores originais da base)
PRODUCT_PT = {
    "Americano": "Americano",
    "Americano with Milk": "Americano com Leite",
    "Cappuccino": "Cappuccino",
    "Cocoa": "Cacau",
    "Cortado": "Cortado",
    "Espresso": "Expresso",
    "Hot Chocolate": "Chocolate Quente",
    "Latte": "Latte",
}

PAYMENT_PT = {
    "card": "Cartão",
    "cash": "Dinheiro",
}


def format_currency(value: float) -> str:
    """Formata valores monetários com separadores no padrão brasileiro.

    O dataset não informa a moeda, então nenhum símbolo é exibido.
    """
    text = f"{value:,.2f}"
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    return text


def format_int(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def style_figure(fig: go.Figure, height: int = 360) -> go.Figure:
    """Aplica o tema escuro do dashboard a uma figura."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, color=TEXT_SECONDARY, size=13),
        margin=dict(l=8, r=16, t=16, b=8),
        hoverlabel=dict(
            bgcolor=SURFACE,
            bordercolor=GRID,
            font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=13),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color=TEXT_SECONDARY),
            bgcolor="rgba(0,0,0,0)",
        ),
        bargap=0.25,
        separators=",.",
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=GRID,
        tickcolor=GRID,
        tickfont=dict(color=TEXT_MUTED),
        title_font=dict(color=TEXT_MUTED, size=12),
        zeroline=False,
    )
    fig.update_yaxes(
        gridcolor=GRID,
        gridwidth=1,
        linecolor=GRID,
        tickfont=dict(color=TEXT_MUTED),
        title_font=dict(color=TEXT_MUTED, size=12),
        zeroline=False,
    )
    return fig


def empty_figure(message: str = "Sem dados para os filtros selecionados",
                 height: int = 360) -> go.Figure:
    """Figura vazia com mensagem, usada quando o filtro não retorna linhas."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5, y=0.5, xref="paper", yref="paper",
        showarrow=False,
        font=dict(size=15, color=TEXT_MUTED),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style_figure(fig, height=height)
