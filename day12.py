#!/usr/bin/env python3
import re
import heapq
from dataclasses import dataclass, field

# More grids... we have some kind of recursive map thing going on here.

example = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

@dataclass
class Room:
  name: str
  rows: int
  cols: int
  recursive_map: [str]
  mundane_map: [str]

  def door_positions(self):
    return {'U': (0, self.cols // 2),
            'R': (self.rows // 2, self.cols - 1),
            'D': (self.rows - 1, self.cols // 2),
            'L': (self.rows // 2, 0)}

  def has_door(self, d):
    return any(k[0] == d or k[1] == d for k in self.door_graph)

  def door_cost(self, d0, d1):
    return (self.door_graph[(d0, d1)] if (d0, d1) in self.door_graph else
            self.door_graph[(d1, d0)] if (d1, d0) in self.door_graph else
            -1)

def read_rooms(s):
  rooms = {}
  state = 'room_name'
  name = None
  recursive_map = []
  mundane_map = []
  for line in s.splitlines() + ['', '']:
    line = line.strip()
    if state == 'room_name':
      m = re.match(r'Room "(.)":', line)
      assert m
      name = m[1]
      state = 'blank_before_recursive'
    elif state == 'blank_before_recursive':
      assert not line
      recursive_map = []
      state = 'recursive'
    elif state == 'recursive':
      if not line:
        mundane_map = []
        state = 'mundane'
      else:
        recursive_map.append(line)
    elif state == 'mundane':
      if not line:
        rooms[name] = Room(name=name,
                           rows=len(recursive_map),
                           cols=len(recursive_map[0]),
                           recursive_map=recursive_map,
                           mundane_map=mundane_map)
        state = 'before_room_name'
      else:
        mundane_map.append(line)
    elif state == 'before_room_name':
      assert not line
      state = 'room_name'
  return rooms

example_rooms = read_rooms(example)

# The goal is to get from anywhere on the left of a huge map to anywhere on the
# right in as few steps as possible. Leaf ("mundane") maps have side length N,
# and the huge map is N**10 on a side, so it's intractable to search.
#
# Leaves have exactly one open square in the middle of each edge, so are just
# a 4 vertex graph of doors U R D L. Adjacent tiles in level n+1 only connect
# at the doors, so we can probably unify vertices along interior edges, leaving
# 4N outside edge vertices per level. But 4N**10 is still intractable.
#
# We probably have to exploit some structure in the real data to do this...
# looking at the maps, a few doors lead to dead ends. Let's skip the example
# data since it's probably a red herring, and look at the real data.

rooms = read_rooms(open('inputs/day12_input.txt').read())

def search_mundane(grid, start, end):
  rows, cols = len(grid), len(grid[0])
  visited = set()
  q = [(0, start)]
  while q:
    steps, p = q.pop(0)
    if p == end: return steps
    if p in visited: continue
    visited.add(p)
    j, i = p
    for dj, di in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
      if 0 <= j + dj < rows and 0 <= i + di < cols and grid[j + dj][i + di] == '.' and not (j + dj, i + di) in visited:
        q.append((steps + 1, (j + dj, i + di)))
  return -1

def build_level0_door_graph(rooms):
  for r in rooms.values():
    G = {}
    for j, (name0, door0) in enumerate(r.door_positions().items()):
      for i, (name1, door1) in enumerate(r.door_positions().items()):
        if name0 != name1 and (name0, name1) not in G and (name1, name0) not in G:
          d = search_mundane(r.mundane_map, door0, door1)
          if d > 0:
            G[(name0, name1)] = d
    #print(r.name, G)
    r.door_graph = G

build_level0_door_graph(rooms)

# Three leaf maps are disconnected, and most only have two doors connected, so
# this might be tractable?
#
# Let's try walking along each edge of level 1 and finding the shortest path
# between e.g. all left doors on the left edge and all right doors on the right
# edge.

def search_recursive(rooms, grid, start, start_door, end, end_door):
  rows, cols = len(grid), len(grid[0])
  visited = set()
  pq = []
  heapq.heappush(pq, (0, start, start_door))
  while pq:
    steps, (j, i), door = heapq.heappop(pq)
    cur_room = grid[j][i]
    if (j, i) == end:
      if door == end_door:
        return steps
      cost = rooms[cur_room].door_cost(door, end_door)
      if cost > 0:
        # cost leaves us standing AT the exit door.
        heapq.heappush(pq, (steps + cost, (j, i), end_door))
    if (j, i, door) in visited:
      continue
    visited.add((j, i, door))
    for dj, di, d, nd in [(-1, 0, 'U', 'D'), (1, 0, 'D', 'U'), (0, -1, 'L', 'R'), (0, 1, 'R', 'L')]:
      if 0 <= j + dj < rows and 0 <= i + di < cols:
        next_room = grid[j + dj][i + di]
        cost = rooms[cur_room].door_cost(door, d)
        if cost > 0 and rooms[next_room].has_door(nd) and not (j + dj, i + di, nd) in visited:
          heapq.heappush(pq, (steps + cost + 1, (j + dj, i + di), nd))
  return -1

# Oh wow, it seems like only one room on the left edge of any recursive
# template has a left door, and only one on the right edge of any template has
# a right door. Exactly in the middle actually. That's quite nice...

def build_recursive_edge_graph(rooms):
  for r in rooms.values():
    # Assert that the data has this cheesy secret property that makes the
    # problem possible.
    for j in range(r.rows):
      left = r.recursive_map[j][0]
      if not rooms[left].has_door('L'): continue
      assert(j == r.rows // 2)
    for j in range(r.rows):
      right = r.recursive_map[j][r.cols - 1]
      if not rooms[right].has_door('R'): continue
      assert(j == r.rows // 2)
    for i in range(r.cols):
      up = r.recursive_map[0][i]
      if not rooms[up].has_door('U'): continue
      assert(i == r.cols // 2)
    for i in range(r.cols):
      down = r.recursive_map[r.rows - 1][i]
      if not rooms[down].has_door('D'): continue
      assert(i == r.cols // 2)
    G = {}
    for j, (name0, door0) in enumerate(r.door_positions().items()):
      for i, (name1, door1) in enumerate(r.door_positions().items()):
        if name0 != name1 and (name0, name1) not in G and (name1, name0) not in G:
          d = search_recursive(rooms, r.recursive_map, door0, name0, door1, name1)
          if d > 0:
            G[(name0, name1)] = d
    r.next_level_door_graph = G
  for r in rooms.values():
    r.door_graph = r.next_level_door_graph

# Now we will expand the map a bunch of times as requested in the problem, and
# examine the graph for room T to see the final R-L cost.

for _ in range(9):
  build_recursive_edge_graph(rooms)

print(rooms["T"].door_graph)