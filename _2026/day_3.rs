use std::fs;

fn main() {
    let path = "_2026/data/day_3_input.txt";
    #[allow(unused_variables)]
    let data = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();
}
