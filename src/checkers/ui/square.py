from textual.containers import Grid
from textual.widgets import Static, Placeholder
from textual.reactive import reactive


class Square(Static):
    # 0 is none, 1 is normal, 2 is king
    piece = reactive(0)
    white_side = reactive(True)

    def validate_piece(self, piece: int) -> int:
        if piece < 0:
            piece = 0
        elif piece > 2:
            piece = 2
        return piece

    def __init__(self, x: int, y: int, **kwargs):
        self.x = x
        self.y = y
        super().__init__(**kwargs)

    def render(self):
        if self.piece == 0:
            return ""
        elif self.piece == 1:
            return f" ,--, \n|    |\n '--' "
        else:
            return f" ,--, \n|king|\n '--' "
        # return f"({self.x},{self.y})\n{self.piece}, {self.white_side}"

    def on_click(self) -> None: 
        if self.piece == 2:
            self.piece = 0
        else:
            self.piece += 1
