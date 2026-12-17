class Pt:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y


pts = [Pt(1, 2), Pt(3, 4)]
for p in pts:
    p.z = p.x + p.y
    print(p.__dict__)
d = pts[0].__dict__
d['x'] = 100
print(pts[0].x, len(d), 'z' in d)
