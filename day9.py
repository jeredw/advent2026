#!/usr/bin/env python3
from copy import deepcopy
from ortools.sat.python import cp_model

# Hoo boy, another grid problem.

def split_grid(s):
  return [[c for c in row.strip()] for row in s.splitlines()]

test_grid = split_grid("""\
...#..
......
F...F.
L..7..
......
...#..
""")

# For part one, we are told traces must have exactly two orthogonal
# connections, and have to repair as many as possible.

traces = {'-', '|', 'F', '7', 'L', 'J'}
right_connection = {'L', '-', 'F'}
no_right_connection = traces - right_connection
left_connection = {'7', '-', 'J'}
no_left_connection = traces - left_connection
down_connection = {'F', '|', '7'}
no_down_connection = traces - down_connection
up_connection = {'L', '|', 'J'}
no_up_connection = traces - up_connection

def get_choices(grid, j, i):
  rows, cols = len(grid), len(grid[0])
  choices = traces.copy()
  if i > 0 and grid[j][i-1] in right_connection:
    choices -= no_left_connection
  if i < cols - 1 and grid[j][i+1] in left_connection:
    choices -= no_right_connection
  if j > 0 and grid[j-1][i] in down_connection:
    choices -= no_up_connection
  if j < rows - 1 and grid[j+1][i] in up_connection:
    choices -= no_down_connection
  if i == 0 or grid[j][i-1] in {'#'} | no_right_connection:
    choices -= left_connection
  if i == cols - 1 or grid[j][i+1] in {'#'} | no_left_connection:
    choices -= right_connection
  if j == 0 or grid[j-1][i] in {'#'} | no_down_connection:
    choices -= up_connection
  if j == rows - 1 or grid[j+1][i] in {'#'} | no_up_connection:
    choices -= down_connection
  return choices

def fix_traces(grid):
  grid = deepcopy(grid)
  rows, cols = len(grid), len(grid[0])
  fixed_something = True
  while fixed_something:
    fixed_something = False
    for j in range(rows):
      for i in range(cols):
        if grid[j][i] != '.':
          continue
        choices = get_choices(grid, j, i)
        if len(choices) == 1:
          grid[j][i] = list(choices)[0]
          fixed_something = True
  return grid

# We need to be able to checksum the answers for part 1...

print_costs = {
  '|': 2,
  '-': 3,
  'F': 5,
  '7': 7,
  'L': 11,
  'J': 13
}

def compute_print_cost(grid):
  cost = 0
  rows, cols = len(grid), len(grid[0])
  for j in range(rows):
    for i in range(cols):
      cost += print_costs.get(grid[j][i], 0) * (1 + j + 1000 * i)
  return cost

assert(compute_print_cost(split_grid("""\
F-7
|#|
L-J
""")) == 50104)

test_grid2 = split_grid("""\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""")
fixed_test_grid2 = fix_traces(test_grid2)
assert(compute_print_cost(fixed_test_grid2) == 1853455)

# Ok, so far so good.

grid = split_grid(open('inputs/day9_input.txt').read())
fixed_grid = fix_traces(grid)
print(compute_print_cost(fixed_grid))

# Now we have to repair remaining traces such that there is a single closed loop.
# We might be able to search this with smart enough pruning, as it's about 2000
# open cells. But they've been pretty mean this year, so let's just use another
# SAT solver... ortools has builtin Hamiltonian cycle constraints!

edges_to_ascii = {
  'ud': '|',
  'ul': 'J',
  'ur': 'L',
  'dl': '7',
  'dr': 'F',
  'lr': '-',
}

def solve_grid(grid):
  rows, cols = len(grid), len(grid[0])
  def node_id(j, i):
    return j * cols + i
  model = cp_model.CpModel()
  arcs = []
  arc_vars = {}
  for j in range(rows):
    for i in range(cols):
      if grid[j][i] == '#':
        continue
      choices = get_choices(grid, j, i) if grid[j][i] == '.' else {grid[j][i]}
      neighbors = []
      if choices & up_connection:
        neighbors.append(node_id(j - 1, i))
      if choices & down_connection:
        neighbors.append(node_id(j + 1, i))
      if choices & left_connection:
        neighbors.append(node_id(j, i - 1))
      if choices & right_connection:
        neighbors.append(node_id(j, i + 1))
      u = node_id(j, i)
      for v in neighbors:
        if (u, v) not in arc_vars:
          arc_uv = model.new_bool_var(f"arc_{u}_{v}")
          arc_vu = model.new_bool_var(f"arc_{v}_{u}")
          arcs.append((u, v, arc_uv))
          arcs.append((v, u, arc_vu))
          arc_vars[(u, v)] = arc_uv
          arc_vars[(v, u)] = arc_vu
  model.add_circuit(arcs)
  solver = cp_model.CpSolver()
  status = solver.solve(model)
  solved_grid = deepcopy(grid)
  assert(status in (cp_model.OPTIMAL, cp_model.FEASIBLE))
  for j in range(rows):
    for i in range(cols):
      u = node_id(j, i)
      edges = ''
      for dj, di, d in [(-1, 0, 'u'), (1, 0, 'd'), (0, -1, 'l'), (0, 1, 'r')]:
        if 0 <= j + dj < rows and 0 <= i + di < cols:
          v = node_id(j + dj, i + di)
          edge_uv = solver.boolean_value(arc_vars[(u, v)]) if (u, v) in arc_vars else False
          edge_vu = solver.boolean_value(arc_vars[(v, u)]) if (v, u) in arc_vars else False
          if edge_vu or edge_uv:
            edges += d
      if grid[j][i] == '.':
        assert(edges in edges_to_ascii)
        solved_grid[j][i] = edges_to_ascii[edges]
      elif grid[j][i] != '#':
        assert(edges_to_ascii[edges] == grid[j][i])
  return solved_grid

assert(compute_print_cost(solve_grid(test_grid)) == 662985)
assert(compute_print_cost(solve_grid(test_grid2)) == 2663193)
print(compute_print_cost(solve_grid(grid)))