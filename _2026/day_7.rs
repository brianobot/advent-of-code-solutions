#![allow(dead_code, unused_variables)]
use std::fmt::Debug;
use std::{
    collections::{HashMap, HashSet},
    fs,
    ops::{Add, Neg, Sub},
};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum TokenType {
    IDENTIFIER,
    NUMBER,
    COMMA,
    IS,
    AT,
    AND,
    FROM,
    BETWEEN,
}

#[derive(Debug, Clone)]
enum Value {
    String(String),
    Number(i32),
}

impl Value {
    fn from_number<T>(number: T) -> Self
    where
        T: Copy
            + PartialOrd
            + Default
            + Neg<Output = T>
            + Add<Output = T>
            + Sub<Output = T>
            + Into<i32>,
    {
        Self::Number(number.into())
    }

    fn from_string(string: String) -> Self {
        Self::String(string)
    }
}

#[derive(Debug, Clone)]
struct Token {
    line: usize,
    value: Option<Value>,
    token_type: TokenType,
}

fn lexer(instructions: Vec<String>) -> Vec<Vec<Token>> {
    let mut out: Vec<Vec<Token>> = Vec::new();
    for (line, instruction) in instructions.iter().enumerate() {
        let mut tokens = Vec::new();
        let mut current_token = String::new();
        for (index, c) in instruction.chars().enumerate() {
            if !c.is_whitespace() {
                current_token.push(c);
            }

            if c.is_whitespace() || index == instruction.len() - 1 {
                let token = current_token.clone();
                current_token.clear();

                match token.as_str() {
                    "is" => tokens.push(Token {
                        line: line + 1,
                        value: None,
                        token_type: TokenType::IS,
                    }),
                    "at" => tokens.push(Token {
                        line: line + 1,
                        value: None,
                        token_type: TokenType::AT,
                    }),
                    "and" => tokens.push(Token {
                        line: line + 1,
                        value: None,
                        token_type: TokenType::AND,
                    }),
                    "from" => tokens.push(Token {
                        line: line + 1,
                        value: None,
                        token_type: TokenType::FROM,
                    }),
                    "between" => tokens.push(Token {
                        line: line + 1,
                        value: None,
                        token_type: TokenType::BETWEEN,
                    }),
                    n if n.contains(",") => {
                        if let Some((first, second)) = n.split_once(",") {
                            tokens.push(Token {
                                line: line + 1,
                                value: Some(Value::from_number(first.parse::<i32>().unwrap())),
                                token_type: TokenType::NUMBER,
                            });
                            tokens.push(Token {
                                line: line + 1,
                                value: None,
                                token_type: TokenType::COMMA,
                            });
                            tokens.push(Token {
                                line: line + 1,
                                value: Some(Value::from_number(second.parse::<i32>().unwrap())),
                                token_type: TokenType::NUMBER,
                            });
                        }
                    }
                    n if n.chars().all(|c| c.is_ascii_uppercase()) => tokens.push(Token {
                        line: line + 1,
                        value: Some(Value::from_string(n.to_string())),
                        token_type: TokenType::IDENTIFIER,
                    }),
                    n => {
                        panic!("unrecognise tokens {n}")
                    }
                }
            }
        }

        out.push(tokens);
    }

    out
}

trait Statement: Debug {
    fn execute(&self, program_state: &mut HashMap<String, (i32, i32)>);
    fn name(&self) -> String;
    fn dependencies(&self) -> Vec<String>;
}

#[derive(Debug)]
struct Position {
    name: String,
    coordinate: (i32, i32),
}

impl Statement for Position {
    fn execute(&self, program_state: &mut HashMap<String, (i32, i32)>) {
        program_state.insert(self.name(), self.coordinate);
    }

    fn name(&self) -> String {
        self.name.clone()
    }

    fn dependencies(&self) -> Vec<String> {
        vec![]
    }
}

#[derive(Debug)]
struct RelativePosition {
    name: String,
    reference: String,
    coordinate: (i32, i32),
}

impl Statement for RelativePosition {
    fn execute(&self, program_state: &mut HashMap<String, (i32, i32)>) {
        let reff = program_state.get(&self.reference);

        #[allow(clippy::single_match)]
        match reff {
            None => return,
            Some(_) => {}
        }

        let (ref_x, ref_y) = reff.unwrap();
        program_state.insert(
            self.name(),
            (self.coordinate.0 + ref_x, self.coordinate.1 + ref_y),
        );
    }

    fn name(&self) -> String {
        self.name.clone()
    }

    fn dependencies(&self) -> Vec<String> {
        vec![self.reference.clone()]
    }
}

#[derive(Debug)]
struct Between {
    name: String,
    first: String,
    second: String,
}

impl Statement for Between {
    fn execute(&self, program_state: &mut HashMap<String, (i32, i32)>) {
        let first = program_state.get(&self.first);
        let second = program_state.get(&self.second);

        match first {
            None => return,
            other => {}
        }

        match second {
            None => return,
            other => {}
        }

        let (first_x, first_y) = first.unwrap();
        let (second_x, second_y) = second.unwrap();
        program_state.insert(
            self.name(),
            (((first_x + second_x) / 2), (first_y + second_y) / 2),
        );
    }

    fn name(&self) -> String {
        self.name.clone()
    }

    fn dependencies(&self) -> Vec<String> {
        vec![self.first.clone(), self.second.clone()]
    }
}

struct Parser {
    tokens: Vec<Token>,
    position: isize,
}

impl Parser {
    fn new(tokens: Vec<Token>) -> Self {
        Self {
            tokens,
            position: -1,
        }
    }

    fn advance(&mut self) -> Token {
        self.position += 1;
        (self.tokens[self.position as usize]).clone()
    }

    fn peek(&self, steps: isize) -> Token {
        (self.tokens[(self.position + steps) as usize]).clone()
    }

    fn expect_identifier(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::IDENTIFIER {
            panic!(
                "expected identifier, found: {:?} - lineno: {}",
                actual_token.token_type, actual_token.line
            );
        }

        actual_token
    }

    fn expect_between(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::BETWEEN {
            panic!("");
        }

        actual_token
    }

    fn expect_number(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::NUMBER {
            panic!("");
        }

        actual_token
    }

    fn expect_comma(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::COMMA {
            panic!("");
        }

        actual_token
    }

    fn expect_from(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::FROM {
            panic!("Expected from found {:?}", actual_token.token_type);
        }

        actual_token
    }

    fn expect_and(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::AND {
            panic!("Expected And foundL {:?}", actual_token.token_type);
        }

        actual_token
    }

    fn expect_is(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::IS {
            panic!("");
        }

        actual_token
    }

    fn expect_at(&mut self) -> Token {
        let actual_token = self.advance();
        if actual_token.token_type != TokenType::AT {
            panic!("");
        }

        actual_token
    }

    fn expect(&mut self, thing: &str) -> Token {
        match thing {
            "identifier" => self.expect_identifier(),
            "between" => self.expect_between(),
            "number" => self.expect_number(),
            "comma" => self.expect_comma(),
            "from" => self.expect_from(),
            "and" => self.expect_and(),
            "is" => self.expect_is(),
            "at" => self.expect_at(),
            n => panic!("unknown token: {n:?}"),
        }
    }

    fn expect_name(&mut self) -> String {
        match self.expect_identifier().value {
            Some(Value::String(s)) => s,
            other => panic!("expected a name, found {other:?}"),
        }
    }

    fn expect_numeric(&mut self) -> i32 {
        match self.expect_number().value {
            Some(Value::Number(s)) => s,
            other => panic!("expected a number, found {other:?}"),
        }
    }

    fn parse_coordinate(&mut self) -> (i32, i32) {
        let x = self.expect_numeric();
        self.expect("comma");
        let y = self.expect_numeric();

        (x, y)
    }

    fn parse_position(&mut self) -> Position {
        let name = self.expect_name();

        self.expect("is");
        self.expect("at");

        let coordinate = self.parse_coordinate();
        Position { name, coordinate }
    }

    fn parse_relative_position(&mut self) -> RelativePosition {
        let name = self.expect_name();

        self.expect("is");
        let coordinate = self.parse_coordinate();
        self.expect("from");

        let reference = self.expect_name();
        RelativePosition {
            name,
            reference,
            coordinate,
        }
    }

    fn parse_between(&mut self) -> Between {
        let name = self.expect_name();

        self.expect("is");
        self.expect("between");

        let first = self.expect_name();
        self.expect("and");
        let second = self.expect_name();

        Between {
            name,
            first,
            second,
        }
    }

    fn statement(&mut self) -> Box<dyn Statement> {
        if self.peek(1).token_type != TokenType::IDENTIFIER {
            panic!(
                "expect first token to be an identifier, found {:?}",
                self.peek(1)
            )
        }

        if self.peek(2).token_type != TokenType::IS {
            panic!(
                "expect first token to be an identifier, found {:?}",
                self.peek(1)
            )
        }

        match self.peek(3).token_type {
            TokenType::AT => Box::new(self.parse_position()),
            TokenType::NUMBER => Box::new(self.parse_relative_position()),
            TokenType::BETWEEN => Box::new(self.parse_between()),
            _ => panic!("unexpected token"),
        }
    }

    fn parse_program(instructions: Vec<Vec<Token>>) -> Vec<Box<dyn Statement>> {
        let mut statements = Vec::new();
        for instruction in instructions {
            statements.push(Parser::new(instruction).statement())
        }

        statements
    }
}

#[derive(Default)]
struct Interpreter {
    symbols: HashMap<String, usize>,
    statements: Vec<Box<dyn Statement>>,
    variables: HashMap<String, (i32, i32)>,
}

impl Interpreter {
    fn new(statements: Vec<Box<dyn Statement>>) -> Self {
        Self {
            statements,
            variables: HashMap::new(),
            ..Default::default()
        }
    }

    fn execute(&mut self) -> HashMap<String, (i32, i32)> {
        self.build_symbols_table();
        let mut dep_graph = self.dependency_graph();
        let order_symbols = Interpreter::sort_all(&mut dep_graph);
        for symbol in order_symbols {
            let statement_index = self.symbols.get(&symbol);
            match statement_index {
                Some(index) => {}
                None => continue,
            }
            let statement = &self.statements[*statement_index.unwrap()];
            statement.execute(&mut self.variables);
        }
        self.variables.clone()
    }

    fn build_symbols_table(&mut self) -> HashMap<String, usize> {
        for (index, statement) in self.statements.iter().enumerate() {
            let name = statement.name();

            self.symbols.insert(name, index);
        }

        self.symbols.clone()
    }

    fn dependency_graph(&self) -> HashMap<String, Vec<String>> {
        let mut graph = HashMap::new();
        for statement in &self.statements {
            graph.insert(statement.name(), statement.dependencies());
        }

        graph
    }

    fn topological_sort(
        graph: &HashMap<String, Vec<String>>,
        start: &str,
        visited: &mut HashSet<String>,
        order: &mut Vec<String>,
    ) -> Vec<String> {
        if visited.contains(start) {
            return order.to_owned();
        }

        visited.insert(start.to_owned());

        let deps = graph.get(start).map(Vec::as_slice).unwrap_or_default();
        for dep in deps {
            Interpreter::topological_sort(graph, dep, visited, order);
        }

        order.push(start.to_owned());
        order.to_owned()
    }

    fn sort_all(graph: &mut HashMap<String, Vec<String>>) -> Vec<String> {
        let mut visited = HashSet::new();
        let mut order = Vec::new();

        for node in graph.keys() {
            if !visited.contains(node) {
                Interpreter::topological_sort(graph, node, &mut visited, &mut order);
            }
        }

        order
    }
}

fn main() {
    let path = "_2026/data/day_7_input.txt";
    #[allow(unused_variables)]
    let instructions = fs::read_to_string(path)
        .expect("failed to read input data")
        .trim()
        .to_string();

    let instructions = instructions
        .lines()
        .map(|line| line.to_string())
        .collect::<Vec<String>>();

    // println!("x: {:?}", instructions);

    let tokens = lexer(instructions);
    let statements = Parser::parse_program(tokens);

    let mut interpreter = Interpreter::new(statements);
    let program_state = interpreter.execute();
    println!("SHOVEL: {:?}", program_state.get("SHOVEL").unwrap());
}
