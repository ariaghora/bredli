# multi-file: classes and functions from another module work like local ones
import shapes
from shapes import Point, area_box, scale_pair
p = Point(3, 4)
print(p.norm2(), p.scale(2).norm2())
q = shapes.Point(1, 2)
print(isinstance(q, Point), type(q).__name__, shapes.__name__)
print(scale_pair(2, 3))
g = scale_pair
print(g(4, 5), area_box(p))
def area_box_from_import(pt: Point) -> int:
    return pt.x * pt.y
print(area_box(p), area_box_from_import(p))
