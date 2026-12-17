class ManyUnused:
    def __init__(self, x: int) -> None:
        self.x = x

    def used(self, y: int) -> int:
        return self.x + y

    def unused_0(self, a: int) -> int:
        return self.x + a + 0

    def unused_1(self, a: int) -> int:
        return self.x + a + 1

    def unused_2(self, a: int) -> int:
        return self.x + a + 2

    def unused_3(self, a: int) -> int:
        return self.x + a + 3

    def unused_4(self, a: int) -> int:
        return self.x + a + 4

    def unused_5(self, a: int) -> int:
        return self.x + a + 5

    def unused_6(self, a: int) -> int:
        return self.x + a + 6

    def unused_7(self, a: int) -> int:
        return self.x + a + 7

    def unused_8(self, a: int) -> int:
        return self.x + a + 8

    def unused_9(self, a: int) -> int:
        return self.x + a + 9

    def unused_10(self, a: int) -> int:
        return self.x + a + 10

    def unused_11(self, a: int) -> int:
        return self.x + a + 11

    def unused_12(self, a: int) -> int:
        return self.x + a + 12

    def unused_13(self, a: int) -> int:
        return self.x + a + 13

    def unused_14(self, a: int) -> int:
        return self.x + a + 14

    def unused_15(self, a: int) -> int:
        return self.x + a + 15

    def unused_16(self, a: int) -> int:
        return self.x + a + 16

    def unused_17(self, a: int) -> int:
        return self.x + a + 17

    def unused_18(self, a: int) -> int:
        return self.x + a + 18

    def unused_19(self, a: int) -> int:
        return self.x + a + 19


obj = ManyUnused(10)
print(obj.used(32))
