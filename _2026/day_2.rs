use std::fs;

#[allow(unused_variables)]
fn calculate_walk_distance(program: String) -> u32 {
    0
}

fn main() {
    let path = "_2026/data/day_2_input.txt";
    let program = fs::read_to_string(path).expect("failed to read input data");
    let distance = calculate_walk_distance(program);
    println!("Distance: {}", distance);
}
