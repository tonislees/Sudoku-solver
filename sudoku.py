from clauses import Clause, get_literal


class SudokuBoard:
    def __init__(self, state_matrix: list[list[int]], mode: str = 'extended'):
        self.state_matrix = state_matrix
        self.board_size = len(state_matrix)
        self.box_size = int(self.board_size ** 0.5)
        self.clauses = set()
        self.mode = mode
        if mode == 'minimal':
            self._generate_minimal_clauses()
        else:
            self._generate_extended_clauses()
        self._add_initial_state_clauses()

    def _generate_minimal_clauses(self) -> None:
        """Generates only the minimal encoding constraints (Cell ALO + Row/Col/Box AMO)."""
        rows = range(1, self.board_size + 1)
        cols = range(1, self.board_size + 1)
        values = range(1, self.board_size + 1)
        # Cell ALO: Each cell must contain at least one value
        self._add_alo_clauses([[(row, col, value) for value in values] for row in rows for col in cols])
        # Row, Col, Box AMO: At most one of each value in each row, column, and box
        self._generate_row_col_box_amo_clauses()

    def _generate_extended_clauses(self) -> None:
        """Generates the extended encoding constraints (minimal + redundant ALO and AMO constraints)."""
        # Cell, Row, Col, Box ALO
        self._generate_alo_clauses()
        # Cell AMO
        self._generate_cell_amo_clauses()
        # Row, Col, Box AMO
        self._generate_row_col_box_amo_clauses()

    def _add_alo_clauses(self, groupings: list[list[tuple[int, int, int]]]) -> None:
        """Helper method that takes a list of literal groups and generates a corresponding clause."""
        for group in groupings:
            literals = {get_literal(row, col, value) for row, col, value in group}
            self.clauses.add(Clause(literals))

    def _generate_alo_clauses(self) -> None:
        """
        Generates all At-Least-one rules:
            - At least one of each number in each row, column, and box
            - At least one number in each cell
        """
        rows = range(1, self.board_size + 1)
        cols = range(1, self.board_size + 1)
        values = range(1, self.board_size + 1)

        # Cell ALO: Each cell (row, col) has at least one value
        self._add_alo_clauses([[(row, col, value) for value in values] for row in rows for col in cols])

        # Row ALO: In each row there is each value at least once
        self._add_alo_clauses([[(row, col, value) for col in cols] for row in rows for value in values])

        # Col ALO: In each col there is each value at least once
        self._add_alo_clauses([[(row, col, value) for row in rows] for col in cols for value in values])

        # Box ALO: In each box there is each value at least once
        self._add_alo_clauses([
            [
                (box_row * self.box_size + delta_row, box_col * self.box_size + delta_col, value)
                for delta_row in range(1, self.box_size + 1) for delta_col in range(1, self.box_size + 1)
            ]
            for box_row in range(self.box_size) for box_col in range(self.box_size) for value in values
        ])

    def _generate_cell_amo_clauses(self) -> None:
        """Creates clauses for the At-Most-One number in cell rule."""
        for row_idx in range(1, self.board_size + 1):
            for col_idx in range(1, self.board_size + 1):
                for value_a in range(1, self.board_size + 1):
                    for value_b in range(value_a + 1, self.board_size + 1):
                        lit_a = get_literal(row_idx, col_idx, value_a)
                        lit_b = get_literal(row_idx, col_idx, value_b)
                        self.clauses.add(Clause({-lit_a, -lit_b}))

    def _generate_row_col_box_amo_clauses(self) -> None:
        """Creates clauses for At-Most-One rules for rows, columns, and boxes."""
        rows = range(1, self.board_size + 1)
        cols = range(1, self.board_size + 1)
        values = range(1, self.board_size + 1)

        # Row AMO: In each row, no two columns have the same value
        for row in rows:
            for value in values:
                for col1 in cols:
                    for col2 in range(col1 + 1, self.board_size + 1):
                        lit1 = get_literal(row, col1, value)
                        lit2 = get_literal(row, col2, value)
                        self.clauses.add(Clause({-lit1, -lit2}))

        # Col AMO: In each column, no two rows have the same value
        for col in cols:
            for value in values:
                for row1 in rows:
                    for row2 in range(row1 + 1, self.board_size + 1):
                        lit1 = get_literal(row1, col, value)
                        lit2 = get_literal(row2, col, value)
                        self.clauses.add(Clause({-lit1, -lit2}))

        # Box AMO: In each box, no two cells have the same value
        for box_row in range(self.box_size):
            for box_col in range(self.box_size):
                cells = [
                    (box_row * self.box_size + r, box_col * self.box_size + c)
                    for r in range(1, self.box_size + 1)
                    for c in range(1, self.box_size + 1)
                ]
                for value in values:
                    for i in range(len(cells)):
                        for j in range(i + 1, len(cells)):
                            r1, c1 = cells[i]
                            r2, c2 = cells[j]
                            lit1 = get_literal(r1, c1, value)
                            lit2 = get_literal(r2, c2, value)
                            self.clauses.add(Clause({-lit1, -lit2}))

    def _add_initial_state_clauses(self) -> None:
        """Generates clauses for initially given values in the state matrix."""
        for row_idx in range(self.board_size):
            for col_idx in range(self.board_size):
                val = self.state_matrix[row_idx][col_idx]
                if val != 0:
                    self.clauses.add(Clause({get_literal(row_idx + 1, col_idx + 1, val)}))

    def print_clauses(self):
        for clause in self.clauses:
            print(clause)


def print_grid(grid):
    """Prints the Sudoku board"""
    if not grid:
        print("No solution found!")
        return
    n = len(grid)
    box_size = int(n ** 0.5)

    dummy_row = []
    for c in range(n):
        if c > 0 and c % box_size == 0:
            dummy_row.append("|")
        dummy_row.append("x")
    line_len = len(" ".join(dummy_row))

    for r in range(n):
        if r > 0 and r % box_size == 0:
            print("-" * line_len)
        row_str = []
        for c in range(n):
            if c > 0 and c % box_size == 0:
                row_str.append("|")
            row_str.append(str(grid[r][c]))
        print(" ".join(row_str))


board_9x9 = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

board_4x4 = [
    [0, 2, 4, 0],
    [1, 0, 0, 3],
    [4, 0, 0, 2],
    [0, 1, 3, 0]
]

if __name__ == "__main__":
    from dpll import dpll

    print("=== Solving 4x4 Sudoku ===")
    sudoku_4x4 = SudokuBoard(board_4x4)
    print(f"Number of generated clauses: {len(sudoku_4x4.clauses)}")
    solution_4x4 = dpll(sudoku_4x4.clauses)
    print("Solution:")
    print_grid(solution_4x4)

    print("\n=== Solving 9x9 Sudoku ===")
    sudoku_9x9 = SudokuBoard(board_9x9)
    print(f"Number of generated clauses: {len(sudoku_9x9.clauses)}")
    solution_9x9 = dpll(sudoku_9x9.clauses)
    print("Solution:")
    print_grid(solution_9x9)