#!/usr/bin/env python3
import re

def parse_rule(line):
  "Parses a location rule from line"
  m = re.match(r'([A-Z]+) is at (\d+),(\d+)', line)
  if m:
    return m[1], ('at', int(m[2]), int(m[3]))
  m = re.match(r'([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)', line)
  if m:
    return m[1], ('from', m[4], int(m[2]), int(m[3]))
  m = re.match(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', line)
  if m:
    return m[1], ('between', m[2], m[3])
  raise ValueError(f'could not parse {line}')

def parse_location_rules(lines):
  "Returns a dictionary of locations and rules"
  rules = {}
  for line in lines:
    name, rule = parse_rule(line)
    # Note: there are duplicate rules for some locations but we're going to
    # ignore them because they only matter for part two.
    rules[name] = rule
  return rules

def search(rules, target, cache=None):
  "Evaluate rules to find target"
  if not cache:
    cache = dict()
  if target in cache:
    return cache[target]
  rule = rules[target]
  predicate = rule[0]
  x, y = (0, 0)
  if predicate == 'at':
    x, y = (rule[1], rule[2])
  elif predicate == 'from':
    from_target = rule[1]
    from_x, from_y = search(rules, from_target, cache)
    x, y = (from_x + rule[2], from_y + rule[3])
  elif predicate == 'between':
    a, b = rule[1], rule[2]
    a_x, a_y = search(rules, a, cache)
    b_x, b_y = search(rules, b, cache)
    x, y = ((a_x + b_x) // 2, (a_y + b_y) // 2)
  cache[target] = (x, y)
  return (x, y)

test_rules = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
assert(search(parse_location_rules(test_rules.splitlines()), 'SHOVEL') == (10185, 13797))

# Seems to work ok...

rules = parse_location_rules(open('inputs/day7_input.txt').readlines())
print(search(rules, 'SHOVEL'))

# Now we want to find X, but there's no rule for X. It's just one of the
# ends in a between rule. In fact, there are all sorts of duplicate rules.
# It is late and I am tired. Let's just use a solver.

from z3 import Real, Solver, sat, unsat

def parse_system(lines, s):
  "Parses location rules as a system of rules"
  for line in lines:
    m = re.match(r'([A-Z]+) is at (\d+),(\d+)', line)
    if m:
      x, y = Real(f"{m[1]}_x"), Real(f"{m[1]}_y")
      s.add(x == int(m[2]))
      s.add(y == int(m[3]))
      continue
    m = re.match(r'([A-Z]+) is ([-+])(\d+),([-+])(\d+) from ([A-Z]+)', line)
    if m:
      x, y = Real(f"{m[1]}_x"), Real(f"{m[1]}_y")
      from_x, from_y = Real(f"{m[6]}_x"), Real(f"{m[6]}_y")
      if m[2] == '+':
        s.add(x == from_x + int(f"{m[3]}"))
      else:
        s.add(x == from_x - int(f"{m[3]}"))
      if m[4] == '+':
        s.add(y == from_y + int(f"{m[5]}"))
      else:
        s.add(y == from_y - int(f"{m[5]}"))
      continue
    m = re.match(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', line)
    if m:
      # Somewhat cruelly, even though all the examples given are exact integers,
      # "between" really means between and we need +0.5 to satisfy the system.
      # Hence we use real instead of int.
      x, y = Real(f"{m[1]}_x"), Real(f"{m[1]}_y")
      a_x, a_y = Real(f"{m[2]}_x"), Real(f"{m[2]}_y")
      b_x, b_y = Real(f"{m[3]}_x"), Real(f"{m[3]}_y")
      s.add(x == (a_x + b_x) / 2)
      s.add(y == (a_y + b_y) / 2)
      continue
    raise ValueError(f'could not parse {line}')

s = Solver()
parse_system(open('inputs/day7_input.txt').readlines(), s)
assert s.check() == sat
m = s.model()
x, y = m[Real('X_x')].as_long(), m[Real('X_y')].as_long()
print(f"{x},{y}")