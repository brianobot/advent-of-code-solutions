use std::fs;

const BASE_PATTERN: [char; 6] = ['r', 'o', 'y', 'g', 'b', 'v'];

fn calculate_walk_distance(program: String) -> usize {
    let mut walks = 0;
    for code in program.chars() {
        println!("Code: {}", code);
        loop {
            walks += 1;

            let current_waypoint = BASE_PATTERN[walks % BASE_PATTERN.len()];

            if current_waypoint == code {
                break;
            }
        }
    }

    walks
}

fn furthest_walk(program: String) -> usize {
    program.len() * 6 - 5
}

fn main() {
    let path = "_2026/data/day_2_input.txt";
    let program = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();
    let distance = calculate_walk_distance(program.clone());
    println!("Distance: {}", distance);

    let longest_walk = furthest_walk(program);
    println!("Optimized Distance: {}", longest_walk);
}
