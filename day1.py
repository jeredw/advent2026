#!/usr/bin/env python3
from collections import Counter
import math

def count_ids(path):
  return Counter([int(line.strip()) for line in open(path).readlines()])

def product_of_three_most_common_ids(count):
  return math.prod(sorted(count, key=lambda n: count[n])[-3:])

def product_of_three_least_common_ids(count):
  return math.prod(sorted(count, key=lambda n: count[n])[:3])

test = count_ids('inputs/day1_test1.txt')
assert product_of_three_most_common_ids(test) == 186276
input1 = count_ids('inputs/day1_input.txt')
print(product_of_three_most_common_ids(input1))
assert product_of_three_least_common_ids(test) == 193050
print(product_of_three_least_common_ids(input1))