from pathlib import Path

import dash
from dash import Dash, html, dcc


BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "src" / "pages"
ASSETS_DIR = BASE_DIR / "src" / "assets"


app = Dash(
    __name__,
    use_pages=True,
    pages_folder=str(PAGES_DIR),
    assets_folder=str(ASSETS_DIR),
)

app.title = "Painel de Vendas da Cafeteria"

app.layout = html.Div(
    className="app-container",
    children=[
        html.Header(
            className="header",
            children=[
                html.Div(
                    "Cafeteria Analytics",
                    className="logo",
                ),

                html.Nav(
                    className="navigation",
                    children=[
                        dcc.Link("Visão Geral", href="/"),
                        dcc.Link("Vendas", href="/sales"),
                        dcc.Link("Produtos", href="/products"),
                    ],
                ),
            ],
        ),

        html.Main(
            className="main-content",
            children=[
                dash.page_container,
            ],
        ),

        html.Footer(
            className="footer",
            children=[
                "Cafeteria Analytics | Painel em Python",
            ],
        ),
    ],
)


if __name__ == "__main__":
    app.run(debug=True)