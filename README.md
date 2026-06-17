# Sudoku DPLL SAT Solver

A Python-based DPLL SAT solver designed to compare different propositional logic encodings of Sudoku rules (minimal vs. extended encoding) on 4x4 and 9x9 boards.

## Project Structure

*   [dpll.py](file:///home/tonis/Documents/projektid/SudokuSolver/dpll.py): DPLL SAT solver implementation.
*   [sudoku.py](file:///home/tonis/Documents/projektid/SudokuSolver/sudoku.py): Translates Sudoku boards into CNF clauses (supporting `minimal` and `extended` modes).
*   [run_benchmark.py](file:///home/tonis/Documents/projektid/SudokuSolver/run_benchmark.py): Generates random solvable boards and benchmarks solving times, unit resolutions, and branchings.
*   [main.py](file:///home/tonis/Documents/projektid/SudokuSolver/main.py): Simple CLI entry point to solve sample boards.
*   [clauses.py](file:///home/tonis/Documents/projektid/SudokuSolver/clauses.py): Literal and Clause representations.

## Setup

Ensure you have `matplotlib` installed for benchmark plotting:

```bash
pip install matplotlib
```

## Running the Code

### 1. Solve Sample Sudokus
To solve the sample 4x4 and 9x9 boards with performance timing:
```bash
python main.py
```

### 2. Run Benchmarks
To compare the encodings and generate plots (saved under `plots/`):
```bash
python run_benchmark.py
```

---

## Brief Tutorial

### Programmatic Sudoku Solving

You can easily load a custom board, convert it to clauses, and solve it:

```python
from sudoku import SudokuBoard, print_grid
from dpll import dpll

# 0 represents empty cells
custom_board = [
    [0, 0, 3, 0],
    [3, 0, 0, 2],
    [2, 0, 0, 1],
    [0, 1, 0, 0]
]

# Create SudokuBoard with 'minimal' or 'extended' rules
sudoku = SudokuBoard(custom_board, mode="extended")

# Solve using the DPLL SAT solver
solution = dpll(sudoku.clauses)

if solution:
    print("Solved Sudoku Grid:")
    print_grid(solution)
else:
    print("Unsatisfiable board!")
```
