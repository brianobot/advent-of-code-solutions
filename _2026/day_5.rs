use itertools::Itertools;
use std::collections::HashSet;
use std::fs;
use std::iter::repeat_n;

fn get_value(seq: Vec<&str>) -> usize {
    let mut out = String::from("0");

    for item in seq {
        let item = item.strip_prefix("[").unwrap();
        let item = item.strip_suffix("]").unwrap();

        match item {
            n if n.as_bytes()[0].is_ascii_digit() && !n.contains("->") => {
                out = if &out == "0" {
                    n.to_string()
                } else {
                    format!("{out}{n}")
                }
            }
            n if n.as_bytes()[0] == b'*' => {
                let _out = out.parse::<usize>().unwrap() * (n[1..]).parse::<usize>().unwrap();
                out = _out.to_string();
            }
            n if n.as_bytes()[0] == b'/' => {
                let _out = if (n[1..]).parse::<usize>().unwrap() != 0usize {
                    out.parse::<usize>().unwrap() / (n[1..]).parse::<usize>().unwrap()
                } else {
                    0
                };
                out = _out.to_string();
            }
            n if n.contains("->") => {
                let (src, dst) = n.split_once("->").unwrap();
                out = out.replace(src, dst);
            }
            "oct" => {
                out = format!("{:o}", out.parse::<usize>().unwrap());
            }
            "bksp" => {
                out = if out.len() > 1 {
                    (out[0..out.len()]).to_string()
                } else {
                    "0".to_string()
                }
            }
            _ => {}
        }
    }

    out.parse::<usize>().unwrap()
}

fn process_buttons(btns: Vec<Vec<&str>>) -> HashSet<usize> {
    let mut unique_results = HashSet::new();
    for seq in btns {
        let result = get_value(seq);
        unique_results.insert(result);
    }

    unique_results
}

fn generate_permutations(btns: Vec<&str>, use_len: bool) -> Vec<Vec<&str>> {
    let max_presses = if use_len { btns.len() } else { 3 };
    let mut out = Vec::with_capacity(1000);
    for i in 1..=max_presses {
        let repeat = repeat_n(btns.clone(), i)
            .multi_cartesian_product()
            .collect::<Vec<Vec<_>>>();
        out.extend_from_slice(&repeat);
    }

    out
}

fn main() {
    let path = "_2026/data/day_5_input.txt";
    let buttons = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();

    let buttons = buttons.split(" ").collect::<Vec<&str>>();

    // part 1
    let btn_pem = generate_permutations(buttons.clone(), false);
    let numbers = process_buttons(btn_pem);
    println!("Sum: {}", numbers.iter().sum::<usize>());

    // part 2
    let btn_pem = generate_permutations(buttons, true);
    let numbers = process_buttons(btn_pem);
    println!("Total Sum: {}", numbers.iter().sum::<usize>());
}
