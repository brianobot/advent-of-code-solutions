import collections
import functools
import operator


def most_common(items: list[int]) -> list[int]:
    counter = collections.Counter(items)
    return [x for (x, _) in counter.most_common(3)]


def least_common(items: list[int]) -> list[int]:
    counter = collections.Counter(items)
    return [int(x) for (x, count) in counter.most_common()[-3:]]


def multiply(ints: list[int]) -> int:
    return functools.reduce(operator.mul, ints)


if __name__ == "__main__":
    # Data is extracted and cleaned at this step
    data = [int(i.strip()) for i in open("_2026/data/day_1_input.txt").readlines()]
    most_com = most_common(data)
    print(multiply(most_com))

    least_com = least_common(data)
    print(multiply(least_com))
