def calculate_walk_distance(program: str):
    base_pattern = ["r", "o", "y", "g", "b", "v"]
    walks = 0
    for code in program:
        while True:
            walks += 1

            current_waypoint = base_pattern[walks % len(base_pattern)]
            # print(f"{code=}, {current_waypoint=}, {walks=}")

            if current_waypoint == code:
                break

    return walks


def rearrange_program(program: str) -> str:
    out = []
    prog = list(program)
    # precendence = {}
    for code in prog:
        out.append(code)
        prog.remove(code)  # removes the first occurence of the code
        while code in prog:
            print(f"{prog=}, {out=}")
            out.append(code)
            prog.remove(code)  # remove all other occurrences as they come up

        # sort the prog such that the next item up for iteration is the best
        prog.sort()

    return "".join(out)


if __name__ == "__main__":
    program = open("_2026/data/day_2_input.txt").read()
    distance = calculate_walk_distance(program)
    print("Distance: ", distance)

    optimized_program = rearrange_program("obbvb")
    optimized_distance = calculate_walk_distance(optimized_program)
    print("Optimizied Distance: ", optimized_distance)
