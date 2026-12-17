values = [1, 2.5]
print(round(values[1]))
more = [0.5, 1.5, 2.5, -0.5, -1.5, 3.14159, 2.675, 1250.0, 7]
print([round(v) for v in more])
print([round(v, 2) for v in more])
print([round(v, -2) for v in more])
print(round(values[0]), round(values[1], 0), round(values[0], None))
