#!/usr/bin/env python3

# For part 1, we'll just naively concatenate strings to make a password using
# the algorithm described.

def make_password(seed, start, length):
  s = seed
  n = 0
  start -= 1
  while len(s) < start + length:
    s += ''.join(reversed(s[n:n + (n + 1)]))
    n = n + 1
  return s[start:start + length]

test_seed, test_start, test_length = 'abcde', 60, 8
assert(make_password(test_seed, test_start, test_length) == 'dceacbed')

# That works...

seed, start, length = 'hqrnpjkg', 1244, 16
print(make_password(seed, start, length))

# Part 2 asks for us to start at a huge offset. We probably need some kind of
# recurrence that lets us map indices back to earlier ones.

# We'll number steps from 0, not 1.
# Before step n, the seed length L(n) = L0 + n(n + 1) / 2
# Then we copy s[2*n-i] -> s[L(n)+i] for i in 0..n (inclusive, since we're counting from 0!)
# So, to find s[j] we can find the first n so that i = j - L(n) < n,
# and then map back to s[2*n-i].

def make_password_recursively(seed, start, length):
  L0 = len(seed)
  start -= 1
  def len_before_step_n(n):
    return L0 + n * (n + 1) // 2
  def find_step_number_and_index(j):
    lower, upper = 0, j
    while lower <= upper:
      n = (lower + upper) // 2
      L = len_before_step_n(n)
      i = j - L
      if 0 <= i < (n + 1):
        return n, i
      if i < 0:
        upper = n - 1
      else:
        lower = n + 1
    assert False
  def index_seed(j):
    if j < L0:
      return seed[j]
    n, i = find_step_number_and_index(j)
    return index_seed(2 * n - i)
  return ''.join(index_seed(j) for j in range(start, start + length))

assert(make_password_recursively(test_seed, test_start, test_length) == 'dceacbed')
assert(make_password(seed, start, length) == make_password_recursively(seed, start, length))
delta = 100000000000000
print(make_password_recursively(seed, delta + start, length))