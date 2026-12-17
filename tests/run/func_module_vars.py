# module-level variables read inside functions, shadowing by locals and params
LIMIT: int = 10
SCALE: float = 2.5
GREETING: str = 'hi'
FLAG: bool = True
counter: int = 100


def over_limit(n: int) -> bool:
    return n > LIMIT


def scaled(x: float) -> float:
    return x * SCALE


def greet(name: str) -> str:
    return GREETING + ', ' + name


def shadow() -> int:
    counter: int = 1
    counter += 1
    return counter


def param_shadow(LIMIT: int) -> int:
    return LIMIT * 2


def read_flag() -> str:
    if FLAG:
        return 'flag on'
    return 'flag off'


print(over_limit(5), over_limit(11), scaled(2.0), greet('bob'))
print(shadow(), counter)
print(param_shadow(4), LIMIT)
print(read_flag())
counter += 1
print(shadow(), counter)
LIMIT = 3
print(over_limit(5), param_shadow(1), LIMIT)
