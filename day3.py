#!/usr/bin/env python3
from collections import defaultdict

def count_squares(grid):
  "Naively count squares in grid, enumerating by side length and top left"
  count = 0
  for side in range(1, len(grid)):
    for j in range(len(grid) - side):
      for i in range(len(grid) - side):
        if (grid[j][i] == '#' and
            grid[j][i + side] == '#' and
            grid[j + side][i] == '#' and
            grid[j + side][i + side] == '#'):
          count += 1
  return count

# Sanity check a couple examples
assert(count_squares(
"""\
#...#
.....
.....
.....
#...#""".split()) == 1)

assert(count_squares(
"""\
.#..#
.....
.....
.#..#
.....""".split()) == 1)

assert(count_squares(
"""\
#.###
.##.#
##.##
.#.#.
.##.#""".split()) == 1)

assert(count_squares(
"""\
#.#.#
.....
#.#.#
.....
#.#.#""".split()) == 5)

assert(count_squares(
"""\
#####
#####
#####
#####
#####""".split()) == 30)

# Ok, that works, let's read the real input.
grid = [line.strip() for line in open('inputs/day3_input.txt').readlines()]
print(count_squares(grid))

# Now we are allowed to "rotate" squares. We'll still enumerate by side length,
# but will also enumerate an edge vector (dx, dy) for each length pointing
# from the upper left to the upper right point, and reflect this to find other points.
# This is a little slow/dumb, but fine for 100x100 grids.

def count_rotated_squares(grid):
  "Naively count rotated squares in the grid"
  count = 0
  n = len(grid)
  def p(j, i):
    return grid[j][i] == '#' if 0 <= j < n and 0 <= i < n else False
  for side in range(1, n):
    for dy in range(side):
      dx = side - dy
      for j in range(n):
        for i in range(n):
          if (p(j, i) and
              p(j + dy, i + dx) and
              p(j + dy + dx, i + dx - dy) and
              p(j + dx, i - dy)):
            count += 1
  return count

# Ok, more examples...
assert(count_rotated_squares(
"""\
#...#
.....
.....
.....
#...#""".split()) == 1)

assert(count_rotated_squares(
"""\
.#...
....#
.....
#....
...#.""".split()) == 1)

assert(count_rotated_squares(
"""\
..#..
.....
#...#
.....
..#..""".split()) == 1)

assert(count_rotated_squares(
"""\
....#..
.......
#......
.......
......#
.......
..#....""".split()) == 1)

assert(count_rotated_squares(
"""\
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""".split()) == 6)

assert(count_rotated_squares(
"""\
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""".split()) == 6)

assert(count_rotated_squares(
"""\
#.###
.##.#
##.##
.#.#.
.##.#""".split()) == 5)

assert(count_rotated_squares(
"""\
#######
#######
#######
#######
#######
#######
#######""".split()) == 196)

# Great, it works.
print(count_rotated_squares(grid))