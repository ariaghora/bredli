# A user class named like a standard-library class (Pattern).
class Pattern:
    def __init__(self, src: str) -> None:
        self.src = src
        self.eval = len(src)

    def compile(self, flags: int) -> str:
        return 'compiled %s %d' % (self.src, flags)


def exec(step: int) -> int:
    return step * 2


def run(compile: int) -> int:
    eval = compile + 1
    return eval


p = Pattern('ab')
print(p.compile(3), p.eval, exec(4), run(5))
