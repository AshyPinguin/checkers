from textual.app import App, ComposeResult
from textual.widgets import Footer, Header
from checkers.ui.board import Board

class Checkers(App):
    BINDINGS = [
        ("j", "move_down", "Move down"),
        ("k", "move_up", "Move up"),
        ("h", "move_left", "Move left"),
        ("l", "move_right", "Move right"),
    ]

    CSS_PATH = [
        "../assets/board.tcss"
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets"""
        yield Header()
        yield Board()
        yield Footer()

    def action_move_down(self) -> None:
        print("moved down")

    def action_move_up(self) -> None:
        print("moved up")

    def action_move_left(self) -> None:
        print("moved left")

    def action_move_right(self) -> None:
        print("moved right")
