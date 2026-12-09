from itertools import product

from icecream import ic


def safe_guard(
    current: str, result: int | str, activate_safe_guard: bool = True
) -> str:
    if activate_safe_guard:
        return str(result) if len(str(result)) <= 4 else current
    return str(result)


def get_value(seq: tuple[str, ...], activate_safe_guard: bool = False) -> int:
    out = "0"
    for item in seq:
        value = item.strip("[]")
        match value:
            case n if n[0].isdigit() and "->" not in n:
                out = safe_guard(
                    out, f"{n}" if out == "0" else f"{out}{n}", activate_safe_guard
                )
            case n if n[0] == "*":
                out = safe_guard(out, int(out) * int(n[1:]))
            case n if n[0] == "/":
                out = safe_guard(
                    out,
                    int(out) // int(n[1:]) if int(n[1:]) != 0 else 0,
                    activate_safe_guard,
                )
                out = f"{out}"
            case n if "->" in n:
                src, dst = n.split("->")
                out = out.replace(src, dst)
            case "oct":
                out = safe_guard(
                    out, oct(int(out)).removeprefix("0o"), activate_safe_guard
                )
            case "bksp":
                out = safe_guard(
                    out, out[0:-1] if len(out) > 1 else "0", activate_safe_guard
                )
            case _:
                pass

    return int(out)


def process_buttons(btns: list[tuple[str, ...]], safe_guard: bool = False) -> set[int]:
    unique_results = set()
    for seq in btns:
        result = get_value(seq, safe_guard)
        unique_results.add(result)
    return unique_results


def generate_permutations(btns: list[str], use_len: bool = False):
    max_presses = len(btns) if use_len else 3
    out: list[tuple[str, ...]] = []
    for i in range(1, max_presses + 1):
        out.extend(product(btns, repeat=i))
    return out


if __name__ == "__main__":
    buttons = open("_2026/data/day_5_input.txt").read().split()

    btn_pem = generate_permutations(buttons)
    ic(btn_pem)
    numbers = process_buttons(
        btn_pem,
    )

    print("Sum: ", sum(numbers))

    # sup_btn_pem = generate_permutations(buttons, True)
    # numbers = process_buttons(btn_pem)

    # print("Super Sum: ", sum(numbers))
