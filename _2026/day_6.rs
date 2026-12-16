use std::{
    collections::{HashMap, HashSet},
    fs, panic,
};

fn parse_graph(connections: Vec<&str>) -> HashMap<u32, HashSet<u32>> {
    let mut graph = HashMap::<u32, HashSet<u32>>::new();
    for line in connections {
        let (node, edges) = line.split_once("-").unwrap();
        for n in edges.split(",") {
            let n = n.trim();
            if n.is_empty() {
                continue;
            }

            let (node, n) = (node.parse::<u32>().unwrap(), n.parse::<u32>().unwrap());
            graph.entry(node).or_default().insert(n);
            graph.entry(n).or_default().insert(node);
        }
    }

    graph
}

fn get_middle_node(mut graph: HashMap<u32, HashSet<u32>>) -> u32 {
    while graph.len() > 1 {
        let boundary;
        {
            boundary = graph
                .iter()
                .filter(|(_, v)| v.len() <= 3)
                .map(|(&id, _)| id)
                .collect::<Vec<_>>();
        }

        if boundary.is_empty() {
            panic!("not a square graph")
        }

        for k in &boundary {
            graph.remove(k);
        }

        for k in graph.values_mut() {
            for id in &boundary {
                k.remove(id);
            }
        }
    }

    if graph.len() == 1 {
        println!("center: {:?}", graph);
        graph.keys().next().copied().unwrap()
    } else {
        println!("No middle: the grid has an even side length");
        0u32
    }
}

fn main() {
    let path = "_2026/data/day_6_input.txt";
    #[allow(unused_variables)]
    let connections = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();

    let connections = connections.lines().collect::<Vec<&str>>();

    let graph = parse_graph(connections);
    println!("graph: {:?}", graph);

    let middle_node = get_middle_node(graph);
    println!("Middle Node: {:?}", middle_node);
}
