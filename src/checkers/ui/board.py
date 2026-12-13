from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Static

from checkers.ui.square import Square

class Board(Grid):
    def compose(self) -> ComposeResult:
        for y in range(8):
            for x in range(8):
                yield Square(x, y, classes=f"checkers-square checkers-square-{"odd" if (y + x) % 2 == 1 else "even"}", id=f"square-{x}-{y}")
