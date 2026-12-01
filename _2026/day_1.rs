use std::{collections::HashMap, fs};

enum Mode {
    MostCommon,
    LeastCommon,
}

fn common(data: Vec<i32>, mode: Mode) -> Vec<i32> {
    let mut counts = HashMap::new();

    for item in data {
        *counts.entry(item).or_insert(0) += 1
    }

    let mut sorted_vec = counts.iter().collect::<Vec<_>>();
    sorted_vec.sort_by_key(|entry| entry.1);

    let data = sorted_vec.iter().map(|entry| *entry.0).collect::<Vec<_>>();

    match mode {
        Mode::LeastCommon => (data[0..3]).to_vec(),
        Mode::MostCommon => {
            let start = data.len().saturating_sub(3);
            (data[start..]).to_vec()
        }
    }
}

fn multiply(items: Vec<i32>) -> i32 {
    items.iter().product()
}

fn main() {
    let data =
        fs::read_to_string("_2026/data/day_1_input.txt").expect("Failed to locate input file");
    let lines = data
        .lines()
        .map(|x| x.trim().parse::<i32>().unwrap())
        .collect::<Vec<i32>>();

    let most_common = common(lines.clone(), Mode::MostCommon);
    println!("{}", multiply(most_common));

    let least_common = common(lines, Mode::LeastCommon);
    println!("{}", multiply(least_common));
}
