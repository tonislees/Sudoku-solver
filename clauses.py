from dataclasses import dataclass

_literal_cache = {}


@dataclass(frozen=True)
class Literal:
    row: int
    col: int
    value: int
    pos: bool

    def __neg__(self):
        return get_literal(self.row, self.col, self.value, not self.pos)

    def __repr__(self):
        sign = "" if self.pos else "¬"
        return f"{sign}p({self.row},{self.col},{self.value})"


def get_literal(row: int, col: int, value: int, pos: bool = True) -> Literal:
    """Given the row, column, and value of a cell, returns a corresponding literal object."""
    key = (row, col, value, pos)

    if not key in _literal_cache:
        _literal_cache[key] = Literal(row, col, value, pos)

    return _literal_cache[key]


@dataclass(frozen=True)
class Clause:
    literals: frozenset[Literal] | set[Literal]

    def __post_init__(self):
        object.__setattr__(self, 'literals', frozenset(self.literals))

    def __repr__(self):
        if not self.literals:
            return "∅"

        sorted_literals = sorted(self.literals, key=lambda lit: str(lit))
        return "{" + " ∨ ".join(str(lit) for lit in sorted_literals) + "}"

    def __len__(self):
        return len(self.literals)