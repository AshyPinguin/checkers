from textual.app import App, ComposeResult
from textual.widgets import Static, Placeholder
from textual.containers import Grid

class Board(Grid):
    def compose(self) -> ComposeResult:
        for y in range(8):
            for x in range(8):
                yield Static(f"{x},{y}",classes=f"checkers-square checkers-square-{"odd" if (y + x) % 2 == 1 else "even"}", id=f"square-{x}-{y}")
