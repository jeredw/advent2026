#!/usr/bin/env python3
from collections import defaultdict
import math

# First we have to read a grid of numbers expressed as a graph, for some reason.

def parse_grid_graph(lines):
  "Parses a square grid from an undirected graph"
  adj = defaultdict(set)
  for line in lines:
    vertex, neighbors_string = line.split('-')
    vertex = int(vertex)
    neighbors = [int(n) for n in neighbors_string.split(',')]
    adj[vertex] = adj[vertex] | set(neighbors)
    for neighbor in neighbors:
      adj[neighbor] = adj[neighbor] | set([vertex])
  # We're expecting a square...
  n = math.sqrt(len(adj))
  assert n == int(n)
  n = int(n)
  grid = [[-1 for _ in range(n)] for _ in range(n)]
  visited = set()
  # Starting from a corner, scan "right" along its edge.
  corners = [v for v in adj if len(adj[v]) == 2]
  p = corners[0]
  for i in range(n):
    grid[0][i] = p
    visited.add(p)
    unvisited_neighbors = list(adj[p] - visited)
    p = min(unvisited_neighbors, key=lambda v: len(adj[v] - visited))
  # Add each new edge "below" the last edge.
  for j in range(1, n):
    for i in range(n):
      north = grid[j-1][i]
      unvisited_neighbors = list(adj[north] - visited)
      assert len(unvisited_neighbors) == 1
      p = unvisited_neighbors[0]
      grid[j][i] = p
      visited.add(p)
  return grid

def middle(grid):
  return grid[len(grid)//2][len(grid)//2]

test_graph = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
test_grid = parse_grid_graph(test_graph.split())
assert(middle(test_grid) == 6)
graph = open('inputs/day6_input.txt').readlines()
grid = parse_grid_graph(graph)
print(middle(grid))

# For part two, we are given the actual desired orientation of the grid with
# some coordinates for known values, but we aren't told how the coordinate
# system works. It appears to be (row + row_offset, col + col_offset)
#
#    20 21 22
# 10 4--9--2    1=11,20
#    |  |  |    2=10,22
# 11 1--6--5    3=12,20 -> 7=12,22
#    |  |  |
# 12 3--8--7

def orient(grid, points):
  n = len(grid)
  for r0, rd in ((0, 1), (n-1, -1)):
    for c0, cd in ((0, 1), (n-1, -1)):
      for r00 in range(40):
        for c00 in range(40):
          for v, (r, c) in points:
            j, i = r0 + rd * (r - r00), c0 + cd * (c - c00)
            if not (0 <= i < n and 0 <= j < n and grid[j][i] == v):
              break
          else:
            return (r0, rd, r00, c0, cd, c00)

def orient_and_find(grid, points, value):
  r0, rd, r00, c0, cd, c00 = orient(grid, points)
  n = len(grid)
  for j in range(n):
    for i in range(n):
      if grid[j][i] == value:
        return ((j - r0) // rd + r00, (i - c0) // cd + c00)

test_grid_oriented_as_in_example = [[4, 9, 2],
                                    [1, 6, 5],
                                    [3, 8, 7]]
test_points = [(1, (11, 20)), (2, (10, 22)), (3, (12, 20))]
assert(orient_and_find(test_grid_oriented_as_in_example, test_points, 7) == (12, 22))
points = [(1, (47, 30)), (2, (29, 59)), (3, (56, 35))]
print(orient_and_find(grid, points, 2026))