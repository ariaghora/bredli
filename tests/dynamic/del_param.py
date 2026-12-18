# Deleting function parameters (del param) in regular functions and generators

def del_and_read(x):
    y = x + 1
    del x
    try:
        return x
    except UnboundLocalError:
        return y

def del_and_rebind(x, z=10):
    a = x + z
    del x
    del z
    x = a * 2
    z = 3
    return x + z

def cond_del(x, flag):
    if flag:
        del x
    try:
        return ("kept", x)
    except UnboundLocalError:
        return ("deleted", -1)

def gen_del_param(n):
    yield n
    del n
    try:
        yield n
    except UnboundLocalError:
        yield -99
    n = 777
    yield n

print("del_and_read:", del_and_read(5))
print("del_and_rebind:", del_and_rebind(4))
print("cond_del_F:", cond_del(10, False))
print("cond_del_T:", cond_del(10, True))
print("gen_del_param:", list(gen_del_param(42)))
