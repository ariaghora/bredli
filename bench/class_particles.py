# classes: a list of Particle objects stepped many times through methods that read and write fields
class Particle:
    def __init__(self, x: float, v: float) -> None:
        self.x = x
        self.v = v
        self.bounces = 0

    def step(self, dt: float) -> None:
        self.x += self.v * dt
        if self.x > 100.0:
            self.x = 200.0 - self.x
            self.v = -self.v
            self.bounces += 1
        elif self.x < 0.0:
            self.x = -self.x
            self.v = -self.v
            self.bounces += 1

    def energy(self) -> float:
        return 0.5 * self.v * self.v


ps: list[Particle] = []
for i in range(1000):
    ps.append(Particle(i * 0.1, 1.0 + i % 13))
for t in range(12000):
    for p in ps:
        p.step(0.01)
total_b: int = 0
e: float = 0.0
for p in ps:
    total_b += p.bounces
    e += p.energy()
print(total_b, e, ps[7].x)
