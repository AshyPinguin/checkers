from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Static

from checkers.ui.square import Square

class Board(Grid):
    def compose(self) -> ComposeResult:
        for y in range(8):
            for x in range(8):
                odd = (y + x) % 2 == 1
                yield Square(x, y, 1 if (y < 3 or y > 4) and odd else 0, y > 4, classes=f"checkers-square checkers-square-{"odd" if odd else "even"}", id=f"square-{x}-{y}")
