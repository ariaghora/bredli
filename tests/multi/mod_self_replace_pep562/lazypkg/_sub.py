from ._base import BaseWidget


class Widget(BaseWidget):
    def __init__(self, *, label: str = "x", count: int = 1) -> None:
        super().__init__(label=label)
        self.count = count

    def summary(self) -> str:
        return f"{self.label}:{self.count}"
