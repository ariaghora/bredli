# PEP 563: from __future__ import annotations stores stringified annotations on runtime classes
from __future__ import annotations

TYPE_CHECKING = False
if TYPE_CHECKING:
    from typing import ClassVar

class Meta(type):
    pass

class Model(metaclass=Meta):
    kind: ClassVar[str]
    count: UndefinedForwardRef = 7
    label: str | None = "ok"

print("Model:", Model.count, Model.label)
print("anns:", sorted(Model.__annotations__.items()))
