import random


# PART (a) — Diagnosing HC Failure Modes


# Standard HC with failure mode detection
# At stuck point:
#   no equal neighbour            -> local maximum
#   equal neighbour, not visited  -> plateau
#   equal neighbour, in visited   -> ridge

def diagnose_hc(landscape, start):
    n       = len(landscape)
    current = start
    visited = {current}
    path    = [current + 1]

    while True:
        left_better  = current > 0   and landscape[current-1] > landscape[current]
        right_better = current < n-1 and landscape[current+1] > landscape[current]
        left_equal   = current > 0   and landscape[current-1] == landscape[current]
        right_equal  = current < n-1 and landscape[current+1] == landscape[current]

        if left_better:
            current -= 1
            path.append(current + 1)

        elif right_better:
            current += 1
            path.append(current + 1)

        else:
            # HC cannot move strictly uphill — determine failure mode
            if not left_equal and not right_equal:
                mode = 'local maximum'
            else:
                # attempt one sideways move to distinguish plateau from ridge
                next_idx = (current - 1) if left_equal else (current + 1)
                path.append(next_idx + 1)
                mode    = 'ridge' if next_idx in visited else 'plateau'
                current = next_idx

            print(f"Terminated at state {current+1} with f={landscape[current]}. "
                  f"Failure mode: {mode}")
            print(f"  Path taken: {' -> '.join(str(s) for s in path)}")
            return current + 1, landscape[current], mode, path

        # check for revisit after any uphill move
        if current in visited:
            mode = 'ridge'
            print(f"Terminated at state {current+1} with f={landscape[current]}. "
                  f"Failure mode: {mode}")
            print(f"  Path taken: {' -> '.join(str(s) for s in path)}")
            return current + 1, landscape[current], mode, path
        visited.add(current)



# Extended HC with sideways moves — needed to expose ridge oscillation
# Runs until revisit (ridge) or no move possible (local max)

def diagnose_hc_ridge(landscape, start):
    n       = len(landscape)
    current = start
    visited = {current}
    path    = [current + 1]

    while True:
        lb = current > 0   and landscape[current-1] > landscape[current]
        rb = current < n-1 and landscape[current+1] > landscape[current]
        le = current > 0   and landscape[current-1] == landscape[current]
        re = current < n-1 and landscape[current+1] == landscape[current]

        if lb:   current -= 1   # uphill left
        elif rb: current += 1   # uphill right
        elif le: current -= 1   # sideways left
        elif re: current += 1   # sideways right
        else:
            mode = 'local maximum'
            print(f"Terminated at state {current+1} with f={landscape[current]}. "
                  f"Failure mode: {mode}")
            print(f"  Path taken: {' -> '.join(str(s) for s in path)}")
            return current + 1, landscape[current], mode, path

        path.append(current + 1)

        if current in visited:
            mode = 'ridge'
            print(f"Terminated at state {current+1} with f={landscape[current]}. "
                  f"Failure mode: {mode}")
            print(f"  Path taken: {' -> '.join(str(s) for s in path)}")
            return current + 1, landscape[current], mode, path

        visited.add(current)



# Three custom landscapes — not reused from Q1/Q2
# L1: local maximum  — state 3 (f=9): both neighbours strictly worse
# L2: plateau        — state 3 (f=8): right neighbour equal, unvisited
# L3: ridge          — sideways moves cause state 2 to be revisited

LANDSCAPE_LOCAL_MAX = [2, 5, 9, 6, 3]
LANDSCAPE_PLATEAU   = [3, 6, 8, 8, 5]
LANDSCAPE_RIDGE     = [4, 7, 7, 7, 4]


def run_part_a():
    print("=" * 60)
    print("PART (a) -- Diagnosing HC Failure Modes")
    print("=" * 60)

    # print all three landscapes
    print("\nLandscapes (1-indexed):")
    for name, L in [("Local Max", LANDSCAPE_LOCAL_MAX),
                    ("Plateau",   LANDSCAPE_PLATEAU),
                    ("Ridge",     LANDSCAPE_RIDGE)]:
        states = "  ".join(str(i+1) for i in range(len(L)))
        values = "  ".join(str(v)   for v in L)
        print(f"\n  {name}:")
        print(f"    State : {states}")
        print(f"    f(s)  : {values}")

    print()
    print("-" * 60)
    print("Landscape 1 -- expected failure: local maximum")
    print("-" * 60)
    diagnose_hc(LANDSCAPE_LOCAL_MAX, start=0)

    print()
    print("-" * 60)
    print("Landscape 2 -- expected failure: plateau")
    print("-" * 60)
    diagnose_hc(LANDSCAPE_PLATEAU, start=0)

    print()
    print("-" * 60)
    print("Landscape 3 -- expected failure: ridge")
    print("  (sideways-move HC used to expose oscillation)")
    print("-" * 60)
    diagnose_hc_ridge(LANDSCAPE_RIDGE, start=0)



# PART (b) — N-Queens with Stochastic HC + Random Restarts


N = 8  # board size — change here to run any N

def count_conflicts(board):
    """Count attacking queen pairs: same row or same diagonal. Lower = better."""
    conflicts = 0
    n = len(board)
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] == board[j]:                     # same row
                conflicts += 1
            if abs(board[i] - board[j]) == abs(i - j):  # same diagonal
                conflicts += 1
    return conflicts


def stochastic_hc_nqueens(board):
    """
    Stochastic HC for N-Queens.
    At each step: collect all column-pair swaps that strictly reduce conflicts.
    Pick one at random (stochastic). Stop when none exist or conflicts = 0.
    """
    current      = board[:]
    current_conf = count_conflicts(current)

    while True:
        better_swaps = []
        n = len(current)
        for i in range(n):
            for j in range(i + 1, n):
                neighbour = current[:]
                neighbour[i], neighbour[j] = neighbour[j], neighbour[i]
                nc = count_conflicts(neighbour)
                if nc < current_conf:
                    better_swaps.append((nc, neighbour))

        if not better_swaps:
            break  # no improving swap — stuck at local optimum

        # stochastic: pick one improving swap uniformly at random
        _, current = random.choice(better_swaps)
        current_conf = count_conflicts(current)

        if current_conf == 0:
            break  # solution found

    return current, current_conf


def print_board(board):
    """Visual board: Q = queen, . = empty. Row 0 at top."""
    n = len(board)
    for row in range(n):
        line = ''.join('Q ' if board[col] == row else '. ' for col in range(n))
        print(f"  {line}")


def solve_nqueens_rrhc(num_restarts):
    """
    RRHC for N-Queens: shuffle a fresh board each restart, run stochastic HC.
    Returns (solution, restarts_used) or (None, num_restarts) if no solution found.
    """
    n = N  # uses global N — no hardcoded 8 in logic
    for restart in range(1, num_restarts + 1):
        board = list(range(n))
        random.shuffle(board)          # random start: one queen per column
        result, conflicts = stochastic_hc_nqueens(board)
        if conflicts == 0:
            return result, restart
    return None, num_restarts


def run_part_b(num_restarts):
    print("=" * 60)
    print(f"PART (b) -- N-Queens (N={N}): Stochastic HC + RRHC")
    print(f"  num_restarts = {num_restarts}")
    print("=" * 60)

    solution, restarts_used = solve_nqueens_rrhc(num_restarts)

    if solution is not None:
        print(f"\n  Solution found!")
        print(f"  Restarts needed : {restarts_used}")
        print(f"  Board state     : {solution}  (board[i] = row of queen in col i)")
        print(f"  Conflicts       : {count_conflicts(solution)}")
        print(f"\n  Board visualisation (row 0 = top):")
        print_board(solution)
    else:
        print(f"\n  No solution found after {num_restarts} restarts.")



# PART (c) — Benchmark: 30 trials per k


def run_part_c(k_values, num_trials):
    print("=" * 60)
    print(f"PART (c) -- Benchmark ({num_trials} trials per k)")
    print("=" * 60)

    print(f"\n  {'k':<6}  {'Success Rate':>14}  {'Avg Restarts to Solution':>26}")
    print("  " + "-" * 52)

    for k in k_values:
        successes      = 0
        total_restarts = 0

        for _ in range(num_trials):
            sol, r = solve_nqueens_rrhc(k)
            if sol is not None:
                successes      += 1
                total_restarts += r

        success_rate = successes / num_trials
        avg_restarts = (total_restarts / successes) if successes > 0 else None
        avg_str      = f"{avg_restarts:.2f}" if avg_restarts is not None else "N/A"

        print(f"  {k:<6}  {success_rate:>14.2f}  {avg_str:>26}")

    print("  " + "-" * 52)
    print("  Success Rate = fraction of trials that found a solution")
    print("  Avg Restarts = average over successful trials only")




def main(seed=42, num_restarts_b=100, k_values=None, num_trials=30):
    # seed: set once here for full reproducibility — change at call site if needed
    if k_values is None:
        k_values = [5, 10, 25, 50, 100]

    random.seed(seed)

    run_part_a()

    print()
    run_part_b(num_restarts=num_restarts_b)

    print()
    run_part_c(k_values=k_values, num_trials=num_trials)


if __name__ == "__main__":
    main()