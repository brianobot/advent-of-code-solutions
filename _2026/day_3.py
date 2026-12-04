def has_right_node(
    forest: list[list[str]], point: tuple[int, int], distance: int
) -> bool:
    r, c = point
    return forest[r][c + distance] == "#"


def has_diagonal_node(
    forest: list[list[str]], point: tuple[int, int], distance: int
) -> bool:
    r, c = point
    return forest[r + distance][c] == "#"


def has_bottom_node(
    forest: list[list[str]], point: tuple[int, int], distance: int
) -> bool:
    r, c = point
    return forest[r + distance][c + distance] == "#"


def count_squares(forest: list[list[str]]) -> int:
    squares = 0
    rows, cols = len(forest), len(forest[0])
    for row, line in enumerate(forest):
        for col, spot in enumerate(line):
            if spot != "#":
                continue

            for i in range(1, min(rows - row, cols - col)):
                point = (row, col)
                if (
                    has_right_node(forest, point, i)
                    and has_diagonal_node(forest, point, i)
                    and has_bottom_node(forest, point, i)
                ):
                    squares += 1
    return squares


if __name__ == "__main__":
    forest = [
        [spot for spot in line.strip()]
        for line in open("_2026/data/day_3_input.txt").readlines()
    ]
    # print(forest)

    squares = count_squares(forest)
    print("Squares: ", squares)
