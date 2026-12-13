#!/usr/bin/env python3
import re
from dataclasses import dataclass
from functools import reduce

# We're running programs for an unusual computer. I love this stuff.

@dataclass
class Arg:
  x: int

def parse_instruction(line):
  add = re.match(r'acc = acc \+ (-?\d+)', line)
  if add: add = Arg(x=int(add[1]))
  sub = re.match(r'acc = (-?\d+) - acc', line)
  if sub: sub = Arg(x=int(sub[1]))
  assert add or sub
  lt = re.search(r' if acc < (-?\d+)$', line)
  if lt: lt = Arg(x=int(lt[1]))
  gt = re.search(r' if acc > (-?\d+)$', line)
  if gt: gt = Arg(x=int(gt[1]))
  return add, sub, lt, gt

def compile_instruction(line):
  add, sub, lt, gt = parse_instruction(line)
  pred = ((lambda acc: acc < lt.x) if lt else
          (lambda acc: acc > gt.x) if gt else
          lambda _: True)
  return ((lambda acc: acc + add.x if pred(acc) else acc) if add else
          (lambda acc: sub.x - acc if pred(acc) else acc))

def compile_program(s):
  instructions = [compile_instruction(line.strip()) for line in s.splitlines()]
  return lambda acc: reduce(lambda acc, f: f(acc), instructions, acc)

test_program = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

test_compiled = compile_program(test_program)
assert(test_compiled(2026) == 3545)

# Ok, that was fun
program = open('inputs/day11_input.txt').read()
compiled = compile_program(program)
print(compiled(2026))

# For part 2, we're asked to figure out how many distinct inputs can produce
# the output 2026. Each predicated instruction potentially doubles the number
# of accs that yield 2026, so we'll need to be more clever than just working
# backwards and enumerating them (there are > 50 predicated instructions in the
# input, and this runs out of steam about halfway through).
#
# Instead, we'll evaluate the program in order over intervals of acc values,
# counting how many ways there are for acc to have each value at each step.

@dataclass
class Interval:
  lo: int
  hi: int

  def intersect(self, other):
    return Interval(max(self.lo, other.lo), min(self.hi, other.hi))

  def empty(self):
    return self.lo > self.hi

def merge_intervals(rs):
  events = []
  for r, count in rs:
    events.append((r.lo, count))
    events.append((r.hi + 1, -count))
  events.sort()
  out = []
  prev_x, total = events[0]
  for x, delta in events[1:]:
    if x > prev_x:
      out.append((Interval(prev_x, x - 1), total))
    prev_x = x
    total += delta
  return out

def count_inputs_that_give_value(s, value):
  inf = 10**30
  empty = Interval(1, 0)
  acc_intervals = [(Interval(-inf, inf), 1)]
  for line in s.splitlines():
    add, sub, lt, gt = parse_instruction(line.strip())
    op = (lambda r: Interval(r.lo + add.x, r.hi + add.x) if add else
                    Interval(sub.x - r.hi, sub.x - r.lo))
    accept = (Interval(gt.x + 1, inf) if gt else
              Interval(-inf, lt.x - 1) if lt else
              Interval(-inf, inf))
    reject = (Interval(-inf, gt.x) if gt else
              Interval(lt.x, inf) if lt else
              empty)
    next_acc_intervals = []
    for r, count in acc_intervals:
      accepted = r.intersect(accept)
      if not accepted.empty():
        next_acc_intervals.append((op(accepted), count))
      rejected = r.intersect(reject)
      if not rejected.empty():
        next_acc_intervals.append((rejected, count))
    acc_intervals = merge_intervals(next_acc_intervals)
  for r, count in acc_intervals:
    if r.lo <= value <= r.hi:
      return count
  assert False

assert(count_inputs_that_give_value(test_program, 2026) == 40)
print(count_inputs_that_give_value(program, 2026))