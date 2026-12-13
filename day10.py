#!/usr/bin/env python3
from typing import Tuple
from dataclasses import dataclass
import heapq

# Oh good, more grids. For part 1, we have to find shortest paths for robots @
# to get to shelters S.

@dataclass
class Grid:
  rows: int
  cols: int
  map: [str]
  robots: Tuple[int, int]
  shelters: Tuple[int, int]

def read_grids(s):
  grids = []
  map = []
  for line in s.splitlines() + ['']:
    line = line.strip()
    if not line:
      robots = []
      shelters = []
      for j, row in enumerate(map):
        for i, ch in enumerate(row):
          if ch == '@':
            robots.append((j, i))
          elif ch == 'S':
            shelters.append((j, i))
      grid = Grid(
        rows=len(map),
        cols=len(map[0]),
        map=map,
        robots=robots,
        shelters=shelters
      )
      grids.append(grid)
      map = []
      continue
    map.append(line)
  return grids

test_grids = read_grids("""\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
""")

# Great, now let's deal with path finding.

def search(grid, r, s):
  visited = set()
  pq = []
  heapq.heappush(pq, (0, r))
  while pq:
    steps, (j, i) = heapq.heappop(pq)
    if (j, i) == s:
      return steps
    visited.add((j, i))
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      jj, ii = j + dj, i + di
      if 0 <= jj < grid.rows and 0 <= ii < grid.cols:
        if not (jj, ii) in visited and grid.map[jj][ii] in ('S', '.'):
          heapq.heappush(pq, (steps + 1, (jj, ii)))
  assert(False)

def checksum_shortest_paths(grids):
  product = 1
  for grid in grids:
    # In our inputs, robots and shelters match up 1:1.
    steps = sum(search(grid, r, s) for r, s in zip(grid.robots, grid.shelters))
    product *= steps
  return product

assert(checksum_shortest_paths(test_grids) == 48384)

# Seems to work...
grids = read_grids(open('inputs/day10_input.txt').read())
print(checksum_shortest_paths(grids))

# For part two, all the robots in each grid are ganged together.

def search_ganged(grid):
  # The search space is large enough that we need A* to finish.
  # We need at least as many more steps as the most distant robot needs.
  dist = [[-1 for _ in range(grid.cols)] for _ in range(grid.rows)]
  def h(rs):
    return max(dist[j][i] for j, i in rs)
  # At first I just tried using Manhattan distance, but that badly
  # underestimates the true cost so was still too slow. So search to find
  # actual distances from each shelter to each robot point. Because each
  # robot and shelter are in a separate component, we can just use one dist
  # array.
  for s in grid.shelters:
    q = [(0, s)]
    while q:
      steps, (j, i) = q.pop()
      dist[j][i] = steps
      for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        jj, ii = j + dj, i + di
        if 0 <= jj < grid.rows and 0 <= ii < grid.cols:
          if dist[jj][ii] == -1 and grid.map[jj][ii] != '#':
            q.append((steps + 1, (jj, ii)))
  visited = set()
  pq = []
  heapq.heappush(pq, (0, 0, grid.robots[:]))
  while pq:
    cost, steps, rs = heapq.heappop(pq)
    if tuple(rs) in visited:
      continue
    if rs == grid.shelters:
      return steps
    visited.add(tuple(rs))
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      rs_next = []
      for j, i in rs:
        jj, ii = j + dj, i + di
        rs_next.append(
          (jj, ii) if (0 <= jj < grid.rows and 0 <= ii < grid.cols and
                       grid.map[jj][ii] != '#') else
          (j, i))
      if rs == rs_next or tuple(rs_next) in visited:
        continue
      heapq.heappush(pq, (steps + 1 + h(rs_next), steps + 1, rs_next))
  assert(False)

def checksum_shortest_paths_ganged(grids):
  product = 1
  for grid in grids:
    steps = search_ganged(grid)
    product *= steps
  return product

assert(checksum_shortest_paths_ganged(test_grids) == 21 * 16 * 34)
print(checksum_shortest_paths_ganged(grids))