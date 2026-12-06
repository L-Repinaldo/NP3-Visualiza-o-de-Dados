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

app.title = "Coffee Sales Dashboard"

app.layout = html.Div(
    className="app-container",
    children=[
        html.Header(
            className="header",
            children=[
                html.Div(
                    "Coffee Analytics",
                    className="logo",
                ),

                html.Nav(
                    className="navigation",
                    children=[
                        dcc.Link("Overview", href="/"),
                        dcc.Link("Sales", href="/sales"),
                        dcc.Link("Products", href="/products"),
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
                "Coffee Analytics | Python Dashboard",
            ],
        ),
    ],
)


if __name__ == "__main__":
    app.run(debug=True)