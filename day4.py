#!/usr/bin/env python3

# We have a weird barcode printer to interface with today (man, if I had a nickel).
# Anyway we have to find the shortest program to print a string.

def find_min_program(barcode):
  "Find a minimum length program to print barcode"
  n = len(barcode)
  for cycle_length in range(1, n + 1):
    # Break the barcode into chunks of length cycle_length and then align them.
    chunks = [barcode[i:i + cycle_length] for i in range(0, n, cycle_length)]
    program = build_program(chunks)
    if program:
      return program

def min_program_len(barcode):
  "Get length of minimal program to print barcode, asserting that there is one"
  program = find_min_program(barcode)
  assert program
  return len(program)

def build_program(chunks):
  "Assemble a program that prints all chunks"
  program = ['_' for i in range(len(chunks[0]))]
  # The program must match at each position in each chunk.
  for chunk in chunks:
    for i, ch in enumerate(chunk):
      if ch == '?':
        pass
      elif program[i] == '_':
        program[i] = ch
      elif ch != program[i]:
        return None
  return [ch if ch != '_' else 'r' for ch in program]

assert(min_program_len('rgbrgbrgbr') == 3)
assert(min_program_len('?rv') == 2)
assert(min_program_len('o??v???y') == 5)
assert(min_program_len('??bg?v??') == 4)
assert(min_program_len('??b?????') == 1)
assert(min_program_len('???') == 1)

# Ok, that seems to work, let's try it.

barcodes = [barcode.strip() for barcode in open('inputs/day4_input.txt').readlines()]
print(sum(min_program_len(barcode) for barcode in barcodes))

# Now I guess we are supposed to concatenate instead? I guess this is a trap in
# case I decided to do this in some silly way?

big_barcode = ''.join(barcodes)
print(min_program_len(big_barcode))