from textual.app import App, ComposeResult
from textual.widgets import Footer, Header
from checkers.ui.board import Board

class Checkers(App):
    CSS_PATH = [
        "../assets/board.tcss"
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets"""
        yield Header()
        yield Board()
        yield Footer()
