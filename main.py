import time
from sudoku import SudokuBoard, board_4x4, board_9x9, print_grid
from dpll import dpll

def solve_and_measure(name, board):
    print(f"\n=== Solving {name} ===")
    start_time = time.time()
    sudoku = SudokuBoard(board)
    print(f"Number of generated clauses: {len(sudoku.clauses)}")
    
    solve_start = time.time()
    solution = dpll(sudoku.clauses)
    solve_end = time.time()
    
    print("Solution:")
    print_grid(solution)
    print(f"Time to generate clauses: {solve_start - start_time:.4f} seconds")
    print(f"Time to solve: {solve_end - solve_start:.4f} seconds")
    print(f"Total time: {solve_end - start_time:.4f} seconds")

if __name__ == "__main__":
    solve_and_measure("4x4 Sudoku", board_4x4)
    solve_and_measure("9x9 Sudoku", board_9x9)
