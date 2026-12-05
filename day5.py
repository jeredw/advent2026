#!/usr/bin/env python3
import re

# Today we are controlling a fancy microwave with weird buttons.

def compile_button(label):
  "Returns a lambda to apply the action of a button to the current display value"
  m = re.match(r'\[([0-9]+)\]', label)
  if m:
    return lambda display: display + m[1] if display != '0' else m[1]
  m = re.match(r'\[\*([0-9]+)\]', label)
  if m:
    return lambda display: str(int(display) * int(m[1]))
  m = re.match(r'\[/([0-9]+)\]', label)
  if m:
    return lambda display: str(int(display) // int(m[1]))
  m = re.match(r'\[([0-9]+)->([0-9]+)\]', label)
  if m:
    return lambda display: display.replace(m[1], m[2])
  if label == '[oct]':
    return lambda display: f'{int(display):o}'
  if label == '[bksp]':
    return lambda display: display[:-1] if len(display) > 1 else '0'
  raise ValueError(f'Could not parse {label}')

def compile_buttons(spec):
  return {label: compile_button(label) for label in spec.split()}

# For the first part, we want to enumerate values reachable after three button presses.

def values_after_three_presses(spec):
  buttons = compile_buttons(spec)
  values = set()
  for label1, button1 in buttons.items():
    display1 = button1('0')
    for label2, button2 in buttons.items():
      display2 = button2(display1)
      for label3, button3 in buttons.items():
        display3 = button3(display2)
        values.add(int(display3))
  return values

assert(sum(values_after_three_presses('[9] [*9] [/2] [1->9] [oct] [bksp]')) == 4268)

# Check the real input now...
spec = open('inputs/day5_input.txt').read().strip()
print(sum(values_after_three_presses(spec)))

# Now we want to enumerate all reachable values, limiting to at most four digits.

def all_values_limiting_display_length(spec):
  buttons = compile_buttons(spec)
  def push_and_limit(button, display):
    updated_display = button(display)
    return display if len(updated_display) > 4 else updated_display
  values = set()
  q = [(button, '0') for button in buttons.values()]
  while q:
    button, display = q.pop()
    values.add(int(display))
    display = push_and_limit(button, display)
    if int(display) not in values:
      for button in buttons.values():
        q.append((button, display))
  return values

assert(sum(all_values_limiting_display_length('[9] [*9] [/2] [1->9] [oct] [bksp]')) == 35332647)
print(sum(all_values_limiting_display_length(spec)))