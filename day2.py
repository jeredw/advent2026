#!/usr/bin/env python3
from collections import defaultdict

# Tabulate the distance between each pair of characters in the cycle.
cycle = 'roygbv'
distance = defaultdict(dict)
for start, start_ch in enumerate(cycle):
  for target in cycle:
    distance[start_ch][target] = (cycle + cycle).find(target, start + 1) - start

def total_distance(program, at='r'):
  "Get total distance from at to end of program"
  d = 0
  for ch in program:
    d += distance[at][ch]
    at = ch
  return d

assert(total_distance('obbvb') == 16)
assert(total_distance('roygbv') == 11)
assert(total_distance('vbgyor') == 30)
assert(total_distance('vvvvvv') == 35)

program = open('inputs/day2_input.txt').read().strip()
print(total_distance(program))

def max_distance(program, at='r'):
  "Get maximum distance from at to end of program, allowing rearrangements"
  d = 0
  program_chars = list(program)
  while program_chars:
    for ch in reversed(sorted(distance[at], key=lambda k: distance[at][k])):
      if ch in program_chars:
        program_chars.remove(ch)
        d += distance[at][ch]
        at = ch
        break
  return d

assert(max_distance('rybryb') == 32)
assert(max_distance('vrvbvg') == 33)
assert(max_distance('groovyyoyo') == 55)
assert(max_distance('roygbvroygbvroygbv') == 103)

print(max_distance(program))