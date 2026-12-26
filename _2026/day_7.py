from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from icecream import ic


class TokenType(Enum):
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    COMMA = "COMMA"
    IS = "IS"
    AT = "AT"
    AND = "AND"
    FROM = "FROM"
    BETWEEN = "BETWEEN"

    def __str__(self) -> str:
        return self.value


@dataclass
class Token:
    type: TokenType
    line: int
    value: None | str | int = None

    def __str__(self) -> str:
        return str(self.type)


def lexer(instructions: list[str]) -> list[list[Token]]:
    out = []
    for line, instruction in enumerate(instructions, start=1):
        tokens = []
        current_token = []
        for index, c in enumerate(instruction):
            if not c.isspace():
                current_token.append(c)

            if c.isspace() or index == len(instruction) - 1:
                token = "".join(current_token)
                current_token.clear()
                match token:
                    case "is":
                        tokens.append(Token(TokenType.IS, line))
                    case "from":
                        tokens.append(Token(TokenType.FROM, line))
                    case "at":
                        tokens.append(Token(TokenType.AT, line))
                    case "and":
                        tokens.append(Token(TokenType.AND, line))
                    case "between":
                        tokens.append(Token(TokenType.BETWEEN, line))
                    case n if "," in token:
                        first, _, second = n.partition(",")
                        tokens.append(Token(TokenType.NUMBER, line, int(first)))
                        tokens.append(Token(TokenType.COMMA, line))
                        tokens.append(Token(TokenType.NUMBER, line, int(second)))
                    case n if n.isdigit():
                        tokens.append(Token(TokenType.NUMBER, line))
                    case n if n.isupper():
                        tokens.append(Token(TokenType.IDENTIFIER, line, n))
                    case unknown:
                        raise ValueError(f"unrecognise tokens: {unknown}")
                continue

        out.append(tokens)
    return out


@dataclass
class Statement(ABC):
    name: str

    @abstractmethod
    def execute(self, interpreter: "Interpreter"):
        pass


@dataclass
class Position(Statement):
    coordinate: tuple[int, int]

    def execute(self, interpreter: "Interpreter"):
        interpreter.variables[self.name] = self.coordinate


@dataclass
class RelativePosition(Statement):
    coordinate: tuple[int, int]
    reference: str

    def execute(self, interpreter: "Interpreter"):
        ref = interpreter.variables.get(self.reference)
        if ref is None:
            return

        ref_x, ref_y = ref
        interpreter.variables[self.name] = (
            self.coordinate[0] + ref_x,
            self.coordinate[1] + ref_y,
        )


@dataclass
class Between(Statement):
    first: str
    second: str

    def execute(self, interpreter: "Interpreter"):
        first = interpreter.variables.get(self.first)
        second = interpreter.variables.get(self.second)

        if first is None or second is None:
            return

        first_x, first_y = first
        second_x, second_y = second
        interpreter.variables[self.name] = (first_x + second_x) // 2, (
            first_y + second_y
        ) // 2


class Parser:
    def __init__(self, tokens: list[Token], position: int = -1):
        self.tokens = tokens
        self.position = position

    def advance(self):
        self.position += 1
        return self.tokens[self.position]

    def peek(self, steps: int = 1):
        return self.tokens[self.position + steps]

    def __getattr__(self, name: str):
        if name.startswith("expect_"):
            _, _, expected_thing = name.partition("_")

            def expect_method():
                actual_token = self.advance()
                if actual_token.type != getattr(TokenType, expected_thing.upper()):
                    raise ValueError(
                        f"expected a {expected_thing}: lineno - {actual_token.line}"
                    )

                return actual_token.value

            return expect_method

        raise AttributeError(
            f"'{type(self).__name__}' object has no attribute '{name}'"
        )

    def expect(self, thing: str):
        return getattr(self, f"expect_{thing}")()

    def parse_coordinate(self) -> tuple[int, int]:
        x = self.expect("number")
        self.expect("comma")
        y = self.expect("number")
        return (x, y)

    def parse_position(self) -> Statement:
        name = self.expect("identifier")

        self.expect("is")
        self.expect("at")

        coordinate = self.parse_coordinate()
        return Position(name, coordinate)

    def parse_relative_position(self) -> Statement:
        name = self.expect("identifier")

        self.expect("is")
        coordinate = self.parse_coordinate()
        self.expect("from")

        reference = self.expect("identifier")

        return RelativePosition(name, coordinate, reference)

    def parse_between(self) -> Statement:
        name = self.expect("identifier")

        self.expect("is")
        self.expect("between")

        first = self.expect("identifier")
        self.expect("and")
        second = self.expect("identifier")
        return Between(name, first, second)

    def statement(self) -> Statement:
        if self.peek().type != TokenType.IDENTIFIER:
            raise ValueError(
                f"expects first token to be an identifier, found {self.peek()}"
            )

        if self.peek(2).type != TokenType.IS:
            raise ValueError(
                f"expect second token to be 'is', found {self.peek(2).type}"
            )

        match self.peek(3).type:
            case TokenType.AT:
                return self.parse_position()
            case TokenType.BETWEEN:
                return self.parse_between()
            case TokenType.NUMBER:
                return self.parse_relative_position()
            case n:
                ic(self.tokens)
                raise ValueError(f"unexpecked Token: {n}")

    @classmethod
    def parse_program(cls, instructions: list[list[Token]]):
        statements: list[Statement] = []
        for instruction in instructions:
            statements.append(Parser(instruction).statement())

        return statements


class Interpreter:
    def __init__(self, statements: list[Statement]):
        self.statements = statements
        self.variables: dict[str, tuple[int, int]] = {}

    def execute(self):
        self.build_symbols_table()
        dep_graph = self.dependency_graph()
        # get the correct order of the statements first
        ordered_symbols = self.sort_all(dep_graph)
        for symbol in ordered_symbols:
            statement_index = self.symbols.get(symbol)
            if statement_index is None:
                continue

            statement = self.statements[statement_index]
            statement.execute(self)

        return self.variables

    def build_symbols_table(self):
        self.symbols = {}
        for index, statement in enumerate(self.statements):
            name = statement.name

            self.symbols[name] = index

        return self.symbols

    def dependency_graph(self) -> dict[str, list[str]]:
        graph: dict[str, list[str]] = {}
        """
        {
            'A': [],
            'B': ['A']
            'C': ['A', 'B']
        }
        """
        for index, statement in enumerate(self.statements):
            graph[statement.name] = Interpreter.dependencies(statement)

        return graph

    @classmethod
    def topological_sort(
        cls,
        graph: dict[str, list[str]],
        start: str,
        visited: set[str] | None = None,
        order: list[str] | None = None,
    ):
        if visited is None:
            visited = set()

        if order is None:
            order = []

        if start in visited:
            return order

        visited.add(start)

        for dep in graph.get(start, []):
            cls.topological_sort(graph, dep, visited, order)

        order.append(start)
        return order

    @classmethod
    def sort_all(cls, graph: dict[str, list[str]]) -> list[str]:
        visited: set[str] = set()
        order: list[str] = []
        for node in graph:
            if node not in visited:
                cls.topological_sort(graph, node, visited, order)
        return order

    @classmethod
    def dependencies(cls, statement: Statement) -> list[str]:
        if isinstance(statement, Position):
            return []

        if isinstance(statement, RelativePosition):
            return [statement.reference]

        if isinstance(statement, Between):
            return [statement.first, statement.second]

        raise ValueError("unknown statement")


if __name__ == "__main__":
    instructions = [
        line.strip() for line in open("_2026/data/day_7_input.txt").readlines()
    ]

    ic(instructions)
    tokens = lexer(instructions)
    statements = Parser.parse_program(tokens)
    interpreter = Interpreter(statements)

    program_state = interpreter.execute()
    ic(program_state["SHOVEL"])
