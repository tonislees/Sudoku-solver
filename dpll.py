import sys
from dataclasses import dataclass

from clauses import Clause

sys.setrecursionlimit(10000)

@dataclass
class SolverStats:
    """Class to track performance metrics of the DPLL search."""
    unit_propagations: int = 0
    branchings: int = 0


class DecisionNode:
    """Class to represent a node in the DPLL decision tree."""
    def __init__(self, literal_str: str = "Root", val: bool = None):
        self.literal_str = literal_str  # Representation of literal (e.g. "p(1,2,3)")
        self.val = val                  # True/False value chosen
        self.status = "PENDING"         # "SAT", "UNSAT", or "BRANCH"
        self.children = []


def dpll(cnf: set[Clause]) -> list[list[int]] | None:
    """
    Standard entry point for solving CNF using DPLL.
    Returns the solved board, or None if unsatisfiable.
    """
    board, _, _ = dpll_solve_with_details(cnf)
    return board


def dpll_solve_with_details(cnf: set[Clause]) -> tuple[list[list[int]] | None, SolverStats, DecisionNode]:
    """
    Exposed entry point that solves CNF using DPLL and returns details
    including statistics and the decision tree structure.
    """
    var_to_id = {}
    id_to_lit = {}

    int_cnf = []
    for clause in cnf:
        int_clause = []
        for lit in clause.literals:
            var = lit if lit.pos else -lit
            if var not in var_to_id:
                new_id = len(var_to_id) + 1
                var_to_id[var] = new_id
                id_to_lit[new_id] = var
            var_id = var_to_id[var]
            lit_id = var_id if lit.pos else -var_id
            int_clause.append(lit_id)
        int_cnf.append(int_clause)

    stats = SolverStats()
    root_node = DecisionNode(literal_str="Root", val=None)

    if any(len(c) == 0 for c in int_cnf):
        root_node.status = "UNSAT"
        return None, stats, root_node

    assignment = {}
    solution = _dpll_solve_details(int_cnf, assignment, stats, root_node, id_to_lit)
    if solution is None:
        return None, stats, root_node

    # Determine the board size from literals
    if not var_to_id:
        return [], stats, root_node
    max_row = max(lit.row for lit in var_to_id.keys())
    max_col = max(lit.col for lit in var_to_id.keys())
    board_size = max(max_row, max_col)

    # Reconstruct the board
    board = [[0] * board_size for _ in range(board_size)]
    for var, var_id in var_to_id.items():
        if solution.get(var_id, False):
            board[var.row - 1][var.col - 1] = var.value

    return board, stats, root_node


def _dpll_solve_details(
    cnf: list[list[int]], 
    assignment: dict[int, bool], 
    stats: SolverStats, 
    current_node: DecisionNode, 
    id_to_lit: dict[int, object]
) -> dict[int, bool] | None:
    """Recursive DPLL solver tracking steps, branches, and the search tree."""
    # Queue-based Unit Propagation
    res = _unit_propagate(cnf, assignment, stats)
    if res is None:
        current_node.status = "UNSAT"
        return None
    cnf, assignment = res

    # Base case: All clauses are satisfied (CNF is empty)
    if not cnf:
        current_node.status = "SAT"
        return assignment

    # Branching: Choose variable from the shortest clause (length >= 2)
    shortest_clause = min(cnf, key=len)
    chosen_var = abs(shortest_clause[0])

    lit_obj = id_to_lit[chosen_var]
    lit_str = str(lit_obj)

    stats.branchings += 1
    current_node.status = "BRANCH"

    # Branch 1: Try setting chosen_var to True
    new_assignment = assignment.copy()
    new_assignment[chosen_var] = True
    simplified_cnf = _simplify_cnf(cnf, chosen_var, True)
    
    child_true = DecisionNode(literal_str=lit_str, val=True)
    current_node.children.append(child_true)
    
    if simplified_cnf is not None:
        sol = _dpll_solve_details(simplified_cnf, new_assignment, stats, child_true, id_to_lit)
        if sol is not None:
            return sol
    else:
        child_true.status = "UNSAT"

    # Branch 2: Try setting chosen_var to False
    new_assignment = assignment.copy()
    new_assignment[chosen_var] = False
    simplified_cnf = _simplify_cnf(cnf, chosen_var, False)
    
    child_false = DecisionNode(literal_str=lit_str, val=False)
    current_node.children.append(child_false)
    
    if simplified_cnf is not None:
        sol = _dpll_solve_details(simplified_cnf, new_assignment, stats, child_false, id_to_lit)
        if sol is not None:
            return sol
    else:
        child_false.status = "UNSAT"

    return None


def _simplify_cnf(cnf: list[list[int]], var: int, val: bool) -> list[list[int]] | None:
    """Simplifies the CNF formula given the assignment var = val."""
    lit = var if val else -var
    neg_lit = -lit
    new_cnf = []
    for clause in cnf:
        if lit in clause:
            # Clause is satisfied, remove it
            continue
        if neg_lit in clause:
            # Remove neg_lit from clause
            if len(clause) == 2:
                # Optimized: avoid list comprehension for unit resolution of 2-clauses
                other = clause[1] if clause[0] == neg_lit else clause[0]
                new_cnf.append([other])
            else:
                new_clause = [x for x in clause if x != neg_lit]
                if not new_clause:
                    return None
                new_cnf.append(new_clause)
        else:
            new_cnf.append(clause)
    return new_cnf


def _unit_propagate(cnf: list[list[int]], assignment: dict[int, bool],
                    stats: SolverStats) -> tuple[list[list[int]], dict[int, bool]] | None:
    """Performs unit propagation using a queue of unit literals, tracking unit resolution steps."""
    queue = [clause[0] for clause in cnf if len(clause) == 1]
    in_queue = set(queue)

    idx = 0
    while idx < len(queue):
        unit_lit = queue[idx]
        idx += 1
        stats.unit_propagations += 1

        var = abs(unit_lit)
        val = (unit_lit > 0)

        assignment[var] = val

        lit = var if val else -var
        neg_lit = -lit
        new_cnf = []
        for clause in cnf:
            if lit in clause:
                continue
            if neg_lit in clause:
                if len(clause) == 2:
                    other = clause[1] if clause[0] == neg_lit else clause[0]
                    if other not in in_queue:
                        queue.append(other)
                        in_queue.add(other)
                    new_cnf.append([other])
                else:
                    new_clause = [x for x in clause if x != neg_lit]
                    if not new_clause:
                        return None
                    if len(new_clause) == 1:
                        new_unit = new_clause[0]
                        if new_unit not in in_queue:
                            queue.append(new_unit)
                            in_queue.add(new_unit)
                    new_cnf.append(new_clause)
            else:
                new_cnf.append(clause)
        cnf = new_cnf

    return cnf, assignment