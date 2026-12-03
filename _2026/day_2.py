def calculate_walk_distance(program: str):
    base_pattern = ["r", "o", "y", "g", "b", "v"]
    walks = 0
    for code in program:
        while True:
            walks += 1

            current_waypoint = base_pattern[walks % len(base_pattern)]
            print(f"{code=}, {current_waypoint=}, {walks=}")

            if current_waypoint == code:
                break

    return walks


def furthest_walk(program: str):
    return len(program) * 6 - 5


if __name__ == "__main__":
    program = open("_2026/data/day_2_input.txt").read()
    distance = calculate_walk_distance(program)
    print("Distance: ", distance)

    longest_walk = furthest_walk(program)
    print(f"Optimizied Distance: {longest_walk}")
