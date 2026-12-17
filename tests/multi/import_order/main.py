print("main start")
import a, b
import c as cc
from a import *
from b import *
import a as again
print(A, B, cc.C, again.A)
print(__name__)
