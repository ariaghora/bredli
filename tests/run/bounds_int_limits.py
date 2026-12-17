# Values landing exactly on the signed 64-bit limits
MAXV: int = 9223372036854775807
MINV: int = -9223372036854775807 - 1
print(MAXV, MINV, MAXV + MINV, MINV + MAXV, MAXV + 0, MINV - 0)
print(MAXV - 1, MINV + 1, MAXV - MAXV, MINV - MINV, -MAXV, -MAXV - 1 == MINV)
print(MAXV * 1, MINV * 1, MAXV * -1, MAXV * 0, MINV * 0, 1 * MINV)
print(4611686018427387903 * 2, 4611686018427387903 * 2 + 1, -4611686018427387904 * 2)
print(3037000499 * 3037000499, 2147483647 * 4294967297, 3 * 3074457345618258602)
print(MAXV // 1, MINV // 1, MAXV // -1, MINV // 2, MAXV // MAXV, MINV // MINV)
print(MAXV % MAXV, MINV % MINV, MAXV % 10, MINV % 10, MAXV % -10, MINV % -10)
print(MINV % -1, MINV % 1, MAXV % -1, MAXV % 1)
print(abs(-9223372036854775807), abs(MAXV), abs(MINV + 1), abs(0))
print(MAXV > MINV, MINV < MAXV, MAXV == MAXV, MINV == -MAXV - 1, MAXV != MINV)
print(min(MAXV, MINV), max(MAXV, MINV), min(MAXV, MAXV - 1), max(MINV, MINV + 1))
print(2 ** 62 - 1 + 2 ** 62, (-2) ** 63 + 1, -(2 ** 62) - 2 ** 62)
print(float(MAXV), float(MINV), MAXV / 1, MINV / 1, MAXV / MINV)
print(MAXV * 1.0, MINV * 1.0, str(MAXV), str(MINV), len(str(MINV)))
