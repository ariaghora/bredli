print("deep loaded")
from .. import util
from ..util import helper as h2


def go() -> int:
    return util.helper(2) + h2(3)
