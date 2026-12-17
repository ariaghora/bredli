# expect-error: deleting a class attribute is not supported
class Config:
    pass


Config.debug = True
del Config.debug
print(1)
