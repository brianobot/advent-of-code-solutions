use std::fs;

fn main() {
    let path = "_2026/data/day_7_input.txt";
    #[allow(unused_variables)]
    let buttons = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();
}
