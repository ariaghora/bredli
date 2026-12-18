# Native _typing C core and unmodified CPython Lib/typing.py differential test
import _typing
import typing
import typing as t
from typing import Union as U
from typing import (
    Any,
    Callable,
    Dict,
    Final,
    Generic,
    List,
    Literal,
    Mapping,
    NamedTuple,
    NewType,
    NoDefault,
    Optional,
    ParamSpec,
    Protocol,
    Sequence,
    TYPE_CHECKING,
    TypeAliasType,
    TypedDict,
    TypeVar,
    TypeVarTuple,
    Union,
    cast,
    get_args,
    get_origin,
    overload,
    runtime_checkable,
)

# Annotations with full typing forms
a_any: Any = 1
a_list: List[int] = [1, 2]
a_dict: Dict[str, int] = {"a": 1}
a_alias: U[int, str] = 1
a_mod_opt: typing.Optional[int] = None
opt_val = Optional
print("annotations:", a_any, a_list, a_dict, a_alias, a_mod_opt, opt_val == t.Optional)

# _typing primitives
print("idfunc:", _typing._idfunc(42), _typing._idfunc("ok"))
print("nodefault:", repr(NoDefault), repr(_typing.NoDefault), NoDefault == _typing.NoDefault)
print("type_checking:", TYPE_CHECKING, typing.TYPE_CHECKING)
print("any:", Any, repr(Any))
print("cast:", cast(int, 42), cast(str, "hello"))

# TypeVar, ParamSpec, TypeVarTuple, TypeAliasType
T = TypeVar("T")
S = TypeVar("S", int, str)
B = TypeVar("B", bound=int, covariant=True, default=bool)
C = TypeVar("C", contravariant=True)
print("typevar-basic:", repr(T), T.__name__, T.__bound__, T.__constraints__, T.__covariant__, T.__contravariant__, T.has_default())
print("typevar-constraints:", repr(S), S.__constraints__)
print("typevar-bound:", repr(B), B.__bound__, B.__covariant__, B.__default__, B.has_default())
print("typevar-contra:", repr(C), C.__contravariant__)

P = ParamSpec("P")
PD = ParamSpec("PD", default=[int, str])
print("paramspec:", repr(P), repr(P.args), repr(P.kwargs), P.args.__origin__ == P, P.kwargs.__origin__ == P)
print("paramspec-def:", repr(PD), PD.__default__, PD.has_default())

Ts = TypeVarTuple("Ts")
print("typevartuple:", repr(Ts), Ts.__name__, Ts.has_default())

MyInt = TypeAliasType("MyInt", int)
MyList = TypeAliasType("MyList", list[T], type_params=(T,))
print("typealias:", repr(MyInt), MyInt.__name__, MyInt.__value__, MyInt.__type_params__)
print("typealias-gen:", repr(MyList), MyList.__type_params__, MyList.__parameters__, repr(MyList[int]))

# Generic classes & substitution
class Box(Generic[T]):
    def __init__(self, value: T) -> None:
        self.value = value

    def get(self) -> T:
        return self.value


b = Box[int](99)
print("generic-box:", b.get(), Box.__parameters__, Box[int].__origin__ == Box, Box[int].__args__, repr(b.__orig_class__))


class Pair(Generic[T, S]):
    def __init__(self, first: T, second: S) -> None:
        self.first = first
        self.second = second


p = Pair[int, str](1, "two")
print("generic-pair:", p.first, p.second, Pair.__parameters__, Pair[int, str].__args__)
print("builtin-generic-subst:", repr(list[T]), list[T].__parameters__, repr(list[T][int]), repr(dict[str, list[T]][int]))

# overload
@overload
def double(x: int) -> int: ...
@overload
def double(x: str) -> str: ...
def double(x):
    return x + x


print("overload:", double(7), double("xy"))

# Union, Optional, PEP 604 runtime union, isinstance / issubclass
u1 = Union[int, str]
u2 = str | int
u3 = Optional[int]
u4 = Union[int, Union[str, float]]
print("union-basic:", repr(u1), u1 == u2, hash(u1) == hash(u2), repr(u3), repr(u4))
print("union-collapse:", Union[int] == int, Union[int, int] == int)
print("union-typevar:", repr(T | int), repr(int | T), repr(T | None), repr((T | int)[str]))
print("union-isinstance:", isinstance(1, u1), isinstance("a", u1), isinstance(1.5, u1), isinstance(None, u3))
print("union-issubclass:", issubclass(bool, u1), issubclass(float, u1), issubclass(type(None), u3))
try:
    Union(1, 2)
    print("union-call: no-error")
except TypeError:
    print("union-call: TypeError")

# Callable, Sequence, Mapping, Literal, Final, get_origin, get_args
c_ty = Callable[[int, str], bool]
s_ty = Sequence[int]
m_ty = Mapping[str, int]
l_ty = Literal["a", 1]
f_ty = Final[int]
print("reprs:", repr(c_ty), "|", repr(s_ty), "|", repr(m_ty), "|", repr(l_ty), "|", repr(f_ty))
print("origin-args-union:", get_origin(u1) == Union, get_args(u1))
print("origin-args-opt:", get_origin(u3) == Union, get_args(u3))
print("origin-args-callable:", get_origin(c_ty), get_args(c_ty))
print("origin-args-seq:", get_origin(s_ty), get_args(s_ty))
print("origin-args-map:", get_origin(m_ty), get_args(m_ty))
print("origin-args-lit:", get_origin(l_ty), get_args(l_ty))
print("origin-args-final:", get_origin(f_ty), get_args(f_ty))
print("origin-args-list:", get_origin(list[int]) == list, get_args(list[int]))

# Protocol + runtime_checkable
@runtime_checkable
class Drawable(Protocol):
    def draw(self) -> str: ...


class Circle:
    def draw(self) -> str:
        return "O"


class Rock:
    pass


print("protocol:", isinstance(Circle(), Drawable), isinstance(Rock(), Drawable), issubclass(Circle, Drawable), issubclass(Rock, Drawable))

# NamedTuple
class Point(NamedTuple):
    x: int
    y: str = "origin"


pt = Point(10)
px, py = pt
print("namedtuple:", pt, px, py, pt.x, pt.y, pt._fields, pt._field_defaults)

# TypedDict
class Movie(TypedDict):
    name: str
    year: int


class OptMovie(TypedDict, total=False):
    title: str
    rating: float


mv: Movie = {"name": "Arrival", "year": 2016}
print("typeddict:", mv, sorted(Movie.__required_keys__), sorted(Movie.__optional_keys__), Movie.__total__)
print("typeddict-opt:", sorted(OptMovie.__required_keys__), sorted(OptMovie.__optional_keys__), OptMovie.__total__)

# NewType
UserId = NewType("UserId", int)
print("newtype:", UserId(123), UserId.__name__, UserId.__supertype__ == int)
