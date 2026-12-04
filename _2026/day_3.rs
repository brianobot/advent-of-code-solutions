use std::{cmp::min, fs};

fn has_right_node(forest: Vec<Vec<char>>, (row, col): (usize, usize), distance: usize) -> bool {
    forest[row + distance][col] == '#'
}

fn has_bottom_node(forest: Vec<Vec<char>>, (row, col): (usize, usize), distance: usize) -> bool {
    forest[row][col + distance] == '#'
}

fn has_diagonal_node(forest: Vec<Vec<char>>, (row, col): (usize, usize), distance: usize) -> bool {
    forest[row + distance][col + distance] == '#'
}

fn count_squares(forest: Vec<Vec<char>>) -> usize {
    let mut squares = 0;
    let (rows, cols) = (forest.len(), &forest[0].len());

    for (row, line) in forest.clone().iter().enumerate() {
        for (col, &spot) in line.iter().enumerate() {
            if spot != '#' {
                continue;
            }

            for i in 1..min(rows - row, cols - col) {
                let point = (row, col);
                if has_right_node(forest.clone(), point, i)
                    && has_bottom_node(forest.clone(), point, i)
                    && has_diagonal_node(forest.clone(), point, i)
                {
                    squares += 1
                }
            }
        }
    }

    squares
}

fn main() {
    let path = "_2026/data/day_3_input.txt";
    #[allow(unused_variables)]
    let forest = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();

    let forest = forest.split("\n").collect::<Vec<&str>>();
    let forest = forest
        .iter()
        .map(|&line| line.chars().collect::<Vec<char>>())
        .collect::<Vec<Vec<char>>>();

    let squares = count_squares(forest);
    println!("Squares: {}", squares);
}
