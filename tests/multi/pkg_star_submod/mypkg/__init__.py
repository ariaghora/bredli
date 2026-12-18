from .sub_a import *
from .sub_b import *

__all__ = (sub_a.__all__ + sub_b.__all__)

def get_private():
    return sub_a._secret
