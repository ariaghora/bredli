class A:
    x = 1
    def f(self):
        return 1

class B(A):
    y = 2

classes = [A, B]
d = {"a": A, "b": B}
print(classes[1] is B, d["a"] is A, A == A, A != B, A in classes)
print(B.__bases__, B.__mro__)
print(A.__bases__, A.__module__, A.__name__, A.__qualname__)
print(type(A), type(B()), type(A) is type)
def mk(c):
    return c()
print(type(mk(B)).__name__, isinstance(mk(B), A))
print(hash(A) == hash(A), repr(A), str(B))
print(sorted(k for k in B.__dict__ if not k.startswith('__')))
print(sorted(k for k in A.__dict__ if not k.startswith('__')))
print(B.__dict__['y'], 'f' in A.__dict__)
