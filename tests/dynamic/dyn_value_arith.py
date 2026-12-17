# arithmetic, bitwise and comparison operators on values taken out of a list: the operand types are known only at run time
nums = [7, 2.5, True, 3, -4, 0]
three = 3
print(nums[0] + nums[1], nums[0] - nums[1], nums[0] * nums[1], nums[0] / nums[3], nums[0] // nums[3], nums[0] % nums[3])
print(nums[1] // nums[3], nums[1] % nums[3], nums[4] // nums[3], nums[4] % nums[3], nums[4] // nums[1], nums[4] % nums[1])
print(nums[2] + nums[2], nums[2] + 1, nums[2] * nums[3], -nums[2], +nums[2], -nums[1], ~nums[0], ~nums[3])
print(nums[0] ** 2, abs(three) ** nums[3], nums[1] ** 2, 2 ** nums[3], nums[4] ** 2, nums[0] ** -1)
print(nums[0] & nums[3], nums[0] | nums[3], nums[0] ^ nums[3], nums[0] << nums[3], nums[0] >> 1)
print(nums[2] & True, nums[2] | False, nums[2] ^ True, nums[2] & nums[2])
print(nums[0] < nums[1], nums[0] == 7.0, nums[2] == 1, nums[3] >= nums[1], nums[4] != -4, nums[5] == False, nums[0] > nums[4] > nums[5])
print(nums[0] + 1, 1 + nums[0], 2.5 + nums[0], nums[1] * 2, 10 - nums[3], 10 / nums[1])
acc = nums[0]
acc += nums[1]
acc *= nums[3]
acc -= nums[4]
print(acc)
big = [4611686018427387904, 1]
print(big[0] + big[1], big[0] - big[1], big[0] // 2, -big[0] - big[0])
