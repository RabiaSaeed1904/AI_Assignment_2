import random
import math

# Index 0-13 internally, displayed as positions 1-14

LANDSCAPE        = [5, 8, 6, 12, 9, 7, 17, 14, 10, 6, 19, 15, 11, 8]
GLOBAL_MAX_STATE = 11  # position 11 has the highest f-value (19)


# Returns all positions whose f-value strictly exceeds both neighbours
def find_local_maxima(landscape):
    maxima = []
    n = len(landscape)
    for i in range(n):
        left_ok  = (i == 0)     or (landscape[i] > landscape[i - 1])
        right_ok = (i == n - 1) or (landscape[i] > landscape[i + 1])
        if left_ok and right_ok:
            maxima.append(i + 1)  # store as 1-indexed
    return maxima


# First-Choice HC: check LEFT neighbour first, then RIGHT
# Move to the first one that is strictly better; stop if neither is

def first_choice_hc(landscape, start):
    n, current = len(landscape), start
    path = [current + 1]
    while True:
        moved = False
        if current > 0 and landscape[current - 1] > landscape[current]:
            current -= 1
            path.append(current + 1)
            moved = True
        elif current < n - 1 and landscape[current + 1] > landscape[current]:
            current += 1
            path.append(current + 1)
            moved = True
        if not moved:
            break  # no better neighbour — at local or global max
    return current + 1, path  # 1-indexed terminal state



# Stochastic HC: collect ALL strictly better neighbours
# Pick one uniformly at random; stop if none exist

def stochastic_hc(landscape, start):
    n, current = len(landscape), start
    path = [current + 1]
    while True:
        better = []
        if current > 0 and landscape[current - 1] > landscape[current]:
            better.append(current - 1)
        if current < n - 1 and landscape[current + 1] > landscape[current]:
            better.append(current + 1)
        if not better:
            break  # no better neighbour — stop
        current = random.choice(better)
        path.append(current + 1)
    return current + 1, path



# Random Restart HC: run HC from random starts repeatedly
# Returns best state found and per-restart detail

def random_restart_hc(landscape, num_restarts, variant='first_choice'):
    best_state  = None
    best_value  = float('-inf')
    all_results = []

    hc_fn = first_choice_hc if variant == 'first_choice' else stochastic_hc

    for _ in range(num_restarts):
        start_0idx          = random.randint(0, len(landscape) - 1)
        terminal_1idx, path = hc_fn(landscape, start_0idx)
        terminal_value      = landscape[terminal_1idx - 1]

        all_results.append((start_0idx + 1, terminal_1idx, path))

        if terminal_value > best_value:
            best_value = terminal_value
            best_state = terminal_1idx

    return best_state, best_value, all_results



# PART (b) HELPERS

# Derive p: run First-Choice HC from every possible start state
# p = fraction of starts that reach the global maximum (state 11)

def derive_p(landscape):
    reaches_global = []
    for i in range(len(landscape)):
        terminal, _ = first_choice_hc(landscape, i)
        if terminal == GLOBAL_MAX_STATE:
            reaches_global.append(i + 1)  # 1-indexed

    p = len(reaches_global) / len(landscape)

    print("=" * 55)
    print("DERIVING p — First-Choice HC from every start state")
    print("=" * 55)
    print(f"{'Start':>6}  {'Terminal':>8}  {'Reaches State 11?':>18}")
    print("-" * 38)
    for i in range(len(landscape)):
        terminal, _ = first_choice_hc(landscape, i)
        found = terminal == GLOBAL_MAX_STATE
        print(f"{i+1:>6}  {terminal:>8}  {'Yes  <--' if found else 'No':>18}")
    print("-" * 38)
    print(f"\nStates leading to global max : {reaches_global}")
    print(f"Count                        : {len(reaches_global)} out of {len(landscape)}")
    print(f"p  =  {len(reaches_global)}/{len(landscape)}  =  {p:.6f}\n")

    return p



# Empirical probability: for each n run RRHC 100 times
# Count how often the global max is found → divide by 100

def empirical_probability(landscape, restart_counts, num_trials=100):
    results = {}
    for n in restart_counts:
        successes = 0
        for _ in range(num_trials):
            # simplified RRHC call — only need best_state
            best_state, _, _ = random_restart_hc(landscape, n)
            if best_state == GLOBAL_MAX_STATE:
                successes += 1
        results[n] = successes / num_trials
    return results



# Theoretical probability using formula P = 1 - (1 - p)^n

def theoretical_probability(p, restart_counts):
    return {n: 1 - (1 - p) ** n for n in restart_counts}



# Print step-by-step theoretical workings for each n

def print_theoretical_workings(p, restart_counts):
    print("=" * 55)
    print("THEORETICAL PROBABILITY — P = 1 - (1 - p)^n")
    print("=" * 55)
    print(f"  p        = 4/14 = {p:.6f}")
    print(f"  (1 - p)  = {1 - p:.6f}\n")
    for n in restart_counts:
        miss = (1 - p) ** n
        hit  = 1 - miss
        print(f"  n = {n:>2}:")
        print(f"    (1-p)^n = ({1-p:.6f})^{n} = {miss:.6f}")
        print(f"    P       = 1 - {miss:.6f} = {hit:.6f}\n")




def main():
    random.seed(42)  # fixed seed for reproducible output

    #  PART (a) 

    # Print landscape
    print("=" * 65)
    print("LANDSCAPE")
    print("=" * 65)
    print("State : " + "  ".join(f"{i+1:>2}" for i in range(len(LANDSCAPE))))
    print("f(s)  : " + "  ".join(f"{v:>2}"   for v in LANDSCAPE))

    # Print all local maxima
    print("\n" + "=" * 65)
    print("LOCAL MAXIMA")
    print("=" * 65)
    local_max = find_local_maxima(LANDSCAPE)
    print(f"Local maxima (1-indexed): {local_max}")
    for pos in local_max:
        tag = "  <- GLOBAL MAX" if pos == GLOBAL_MAX_STATE else ""
        print(f"  State {pos:>2}  f = {LANDSCAPE[pos-1]}{tag}")

    # Run RRHC under both variants, print restart-by-restart table
    for variant in ['first_choice', 'stochastic']:
        print("\n" + "=" * 65)
        print(f"RRHC | variant = {variant.upper()} | restarts = 20")
        print("=" * 65)

        best_state, best_value, all_results = random_restart_hc(
            LANDSCAPE, 20, variant=variant
        )

        print(f"{'Restart':>7}  {'Start':>5}  {'Terminal':>8}  "
              f"{'f(terminal)':>11}  {'Global Max?':>11}  Path")
        print("-" * 65)

        for r, (start, terminal, path) in enumerate(all_results, 1):
            f_val    = LANDSCAPE[terminal - 1]
            found_gm = "Yes" if terminal == GLOBAL_MAX_STATE else "No"
            path_str = " -> ".join(str(s) for s in path)
            print(f"{r:>7}  {start:>5}  {terminal:>8}  "
                  f"{f_val:>11}  {found_gm:>11}  {path_str}")

        print("-" * 65)
        tag = "Global Maximum" if best_state == GLOBAL_MAX_STATE else "NOT global max"
        print(f"  Best: state {best_state}  f = {best_value}  [{tag}]")

    # ── PART (b) 

    RESTART_COUNTS = [1, 3, 5, 10, 20]
    NUM_TRIALS     = 100

    print("\n\n" + "=" * 65)
    print("PART (b)")
    print("=" * 65)

    # Step 1: derive p from First-Choice HC traces
    p = derive_p(LANDSCAPE)

    # Step 2: show theoretical calculation for each n
    print_theoretical_workings(p, RESTART_COUNTS)

    # Step 3: run 100 independent trials per n to get empirical probabilities
    emp  = empirical_probability(LANDSCAPE, RESTART_COUNTS, NUM_TRIALS)
    theo = theoretical_probability(p, RESTART_COUNTS)

    # Step 4: print comparison table
    print("=" * 55)
    print(f"COMPARISON TABLE  ({NUM_TRIALS} trials per n)")
    print("=" * 55)
    print(f"{'n':>4}  {'Empirical P':>12}  {'Theoretical P':>14}  {'Gap |E-T|':>10}")
    print("-" * 46)
    for n in RESTART_COUNTS:
        e   = emp[n]
        t   = theo[n]
        gap = abs(e - t)
        print(f"{n:>4}  {e:>12.4f}  {t:>14.4f}  {gap:>10.4f}")
    print("-" * 46)



# PART (c) HELPERS

# Plateau landscape: state 8 f-value changed from 14 to 17
# Creates a flat region where states 7 and 8 both have f=17

PLATEAU_LANDSCAPE = [5, 8, 6, 12, 9, 7, 17, 17, 10, 6, 19, 15, 11, 8]
PLATEAU_STATES    = {7, 8}  # 1-indexed positions that form the plateau



# RRHC with plateau counter built in
# Counts how many restarts terminate ON the plateau (state 7 or 8)

def random_restart_hc_plateau(landscape, num_restarts):
    best_state    = None
    best_value    = float('-inf')
    all_results   = []
    plateau_count = 0  # tracks restarts that got stuck on plateau

    for _ in range(num_restarts):
        start_0idx          = random.randint(0, len(landscape) - 1)
        terminal_1idx, path = first_choice_hc(landscape, start_0idx)
        terminal_value      = landscape[terminal_1idx - 1]

        all_results.append((start_0idx + 1, terminal_1idx, path))

        # increment if this restart ended on the plateau
        if terminal_1idx in PLATEAU_STATES:
            plateau_count += 1

        if terminal_value > best_value:
            best_value = terminal_value
            best_state = terminal_1idx

    return best_state, best_value, all_results, plateau_count



# Print restart-by-restart table with plateau column

def print_plateau_table(all_results, landscape, label):
    print(f"\n  [{label}]")
    print(f"  {'#':>3}  {'Start':>5}  {'Terminal':>8}  {'f':>4}"
          f"  {'GM?':>4}  {'Plateau?':>8}  Path")
    print("  " + "-" * 68)
    for r, (start, terminal, path) in enumerate(all_results, 1):
        f_val = landscape[terminal - 1]
        gm    = "Yes" if terminal == GLOBAL_MAX_STATE else "No"
        plat  = "Yes" if terminal in PLATEAU_STATES   else "No"
        pstr  = " -> ".join(str(s) for s in path)
        print(f"  {r:>3}  {start:>5}  {terminal:>8}  {f_val:>4}"
              f"  {gm:>4}  {plat:>8}  {pstr}")
    print("  " + "-" * 68)



# Run 100 trials per restart count on both landscapes
# Returns discovery rate and average plateau stops per n

def run_plateau_experiment(restart_counts, num_trials=100):
    print(f"\n  {'n':>4}  {'P(GM) Orig':>11}  {'P(GM) Plat':>11}"
          f"  {'Drop':>6}  {'Avg Plat Stops Orig':>20}  {'Avg Plat Stops Plat':>20}")
    print("  " + "-" * 80)

    for n in restart_counts:
        gm_o, gm_p, ps_o, ps_p = 0, 0, 0, 0
        random.seed(42)
        for _ in range(num_trials):
            bs_o, _, _, pc_o = random_restart_hc_plateau(LANDSCAPE,        n)
            bs_p, _, _, pc_p = random_restart_hc_plateau(PLATEAU_LANDSCAPE, n)
            if bs_o == GLOBAL_MAX_STATE: gm_o += 1
            if bs_p == GLOBAL_MAX_STATE: gm_p += 1
            ps_o += pc_o
            ps_p += pc_p

        p_o   = gm_o / num_trials
        p_p   = gm_p / num_trials
        drop  = p_o - p_p
        aps_o = ps_o / num_trials
        aps_p = ps_p / num_trials

        print(f"  {n:>4}  {p_o:>11.4f}  {p_p:>11.4f}"
              f"  {drop:>6.4f}  {aps_o:>20.2f}  {aps_p:>20.2f}")

    print("  " + "-" * 80)


def main_c():
    RESTART_COUNTS = [1, 3, 5, 10, 20, 50, 100]

    #Print both landscapes side by side 
    print("\n\n" + "=" * 65)
    print("PART (c)")
    print("=" * 65)
    print(f"\n  {'State':<10}", end="")
    for i in range(14): print(f"{i+1:>4}", end="")
    print(f"\n  {'Original':<10}", end="")
    for v in LANDSCAPE:         print(f"{v:>4}", end="")
    print(f"\n  {'Plateau':<10}", end="")
    for v in PLATEAU_LANDSCAPE: print(f"{v:>4}", end="")
    print(f"\n\n  Change: state 8  f(8): 14 -> 17")
    print(f"  Effect: states 7 and 8 both have f=17 — plateau")
    print(f"  HC uses strict inequality so equal neighbours cause it to stop")

    # Trace all 14 starts on both landscapes
    print(f"\n  {'Start':>5}  {'Orig Terminal':>14}  {'Plat Terminal':>13}  {'Changed?':>9}")
    print("  " + "-" * 48)
    for i in range(14):
        o_term, _ = first_choice_hc(LANDSCAPE,        i)
        p_term, _ = first_choice_hc(PLATEAU_LANDSCAPE, i)
        changed   = "YES <--" if o_term != p_term else "No"
        print(f"  {i+1:>5}  {o_term:>14}  {p_term:>13}  {changed:>9}")
    print("  " + "-" * 48)

    # ── RRHC 20 restarts on original (same seed both runs = fair) ─
    print("\n" + "=" * 65)
    print("RRHC (20 restarts) — ORIGINAL LANDSCAPE")
    print("=" * 65)
    random.seed(42)
    best, bval, res_orig, pc_orig = random_restart_hc_plateau(LANDSCAPE, 20)
    print_plateau_table(res_orig, LANDSCAPE, "Original")
    gm_orig = sum(1 for _, t, _ in res_orig if t == GLOBAL_MAX_STATE)
    print(f"\n  GM discovery rate : {gm_orig}/20 = {gm_orig/20:.4f}")
    print(f"  Plateau stops     : {pc_orig} out of 20 restarts")

    # RRHC 20 restarts on plateau landscape 
    print("\n" + "=" * 65)
    print("RRHC (20 restarts) — PLATEAU LANDSCAPE  [f(8)=17]")
    print("=" * 65)
    random.seed(42)  # same seed → identical random starts → fair comparison
    best, bval, res_plat, pc_plat = random_restart_hc_plateau(PLATEAU_LANDSCAPE, 20)
    print_plateau_table(res_plat, PLATEAU_LANDSCAPE, "Plateau")
    gm_plat = sum(1 for _, t, _ in res_plat if t == GLOBAL_MAX_STATE)
    print(f"\n  GM discovery rate : {gm_plat}/20 = {gm_plat/20:.4f}")
    print(f"  Plateau stops     : {pc_plat} out of 20 restarts")

    # Before vs after summary table 
    print("\n" + "=" * 65)
    print("SUMMARY TABLE — BEFORE vs AFTER PLATEAU MODIFICATION")
    print("=" * 65)
    print(f"\n  {'Landscape':<22}  {'Restarts':>8}  {'GM Found':>8}"
          f"  {'Disc. Rate':>10}  {'Plateau Stops':>13}")
    print("  " + "-" * 67)
    print(f"  {'Original (f8=14)':<22}  {20:>8}  {gm_orig:>8}"
          f"  {gm_orig/20:>10.4f}  {pc_orig:>13}")
    print(f"  {'Plateau  (f8=17)':<22}  {20:>8}  {gm_plat:>8}"
          f"  {gm_plat/20:>10.4f}  {pc_plat:>13}")
    print("  " + "-" * 67)

    # Does more restarts overcome the plateau? 
    print("\n" + "=" * 65)
    print("DOES MORE RESTARTS OVERCOME THE PLATEAU? (100 trials each)")
    print("=" * 65)
    run_plateau_experiment(RESTART_COUNTS)


if __name__ == "__main__":
    main()
    main_c()