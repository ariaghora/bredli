class Template:
    def format(self, x: int) -> str:
        return str(x)


vs = [Template(), '{}']
print(vs[0].format(1))
print(vs[1].format(1))
