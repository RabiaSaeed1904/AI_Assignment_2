import random



demands = [
    12, 45, 23, 67, 34, 19,   # row 0: zones  0- 5
    56, 38, 72, 15, 49, 61,   # row 1: zones  6-11
    27, 83, 41, 55, 30, 77,   # row 2: zones 12-17
    64, 18, 52, 39, 71, 26,   # row 3: zones 18-23
    44, 91, 33, 58, 22, 85,   # row 4: zones 24-29
    16, 69, 47, 74, 31, 53    # row 5: zones 30-35
]

SUPPLY_PENALTY = 5
NUM_DRIVERS    = 10
GRID_SIZE      = 36



# PART (a) — PROBLEM FOUNDATION


def state_fitness(state, demands):
    """
    Computes objective value for a given placement.
    state   : a Python set of 10 zone indices
    demands : list of 36 demand values
    Returns : sum of demands at placed zones minus supply penalty
    """
    total_demand = sum(demands[zone] for zone in state)
    penalty      = SUPPLY_PENALTY * NUM_DRIVERS   # always 5 * 10 = 50
    return total_demand - penalty


def get_neighbours(state):
    """
    Generates all neighbours of a state.
    A neighbour swaps ONE driver from a placed zone to any unoccupied zone.
    Each neighbour differs by exactly one zone substitution.
    Number of neighbours = 10 * (36 - 10) = 10 * 26 = 260
    Returns: list of sets, each of size 10 with no duplicates
    """
    neighbours = []
    all_zones  = set(range(GRID_SIZE))
    unoccupied = all_zones - state

    for placed_zone in state:
        for empty_zone in unoccupied:
            neighbour = (state - {placed_zone}) | {empty_zone}
            neighbours.append(neighbour)

    return neighbours


def random_state():
    """
    Generates a valid random initial state.
    Samples 10 unique zone indices from {0..35} without replacement.
    Returns: a Python set of 10 zone indices
    """
    return set(random.sample(range(GRID_SIZE), NUM_DRIVERS))


def part_a_verification():
    print("=" * 60)
    print("PART (a) — Problem Foundation Verification")
    print("=" * 60)

    for i in range(1, 4):
        state      = random_state()
        fitness    = state_fitness(state, demands)
        neighbours = get_neighbours(state)

        print(f"\nRandom State {i}:")
        print(f"  Zones placed      : {sorted(state)}")
        print(f"  Fitness           : {fitness}")
        print(f"  Num neighbours    : {len(neighbours)}")

        all_valid = all(
            len(n) == NUM_DRIVERS and isinstance(n, set)
            for n in neighbours
        )
        print(f"  All neighbours valid (size=10, no duplicates): {all_valid}")

    print()
    print("Expected number of neighbours = 10 * 26 = 260")
    print("(10 placed zones x 26 unoccupied zones)")



# PART (b) — RANDOM RESTART HILL CLIMBING


def hc_driver(state, demands, variant='stochastic'):
    """
    A single Hill Climbing run.
    variant : 'first_choice' or 'stochastic'
    Returns : (final_state, final_fitness, steps)
    """
    current         = state
    current_fitness = state_fitness(current, demands)
    steps           = 0

    while True:
        neighbours = get_neighbours(current)

        if variant == 'first_choice':
            # Move immediately on the first improvement found
            moved = False
            for neighbour in neighbours:
                n_fitness = state_fitness(neighbour, demands)
                if n_fitness > current_fitness:
                    current         = neighbour
                    current_fitness = n_fitness
                    steps          += 1
                    moved           = True
                    break           # first choice — stop looking immediately
            if not moved:
                break

        elif variant == 'stochastic':
            # Collect ALL improving neighbours, pick one at random
            improving = [
                n for n in neighbours
                if state_fitness(n, demands) > current_fitness
            ]
            if not improving:
                break
            current         = random.choice(improving)
            current_fitness = state_fitness(current, demands)
            steps          += 1

    return (current, current_fitness, steps)


def rrhc_driver(num_restarts, demands, variant='stochastic'):
    """
    Random Restart Hill Climbing.
    Runs HC from num_restarts different random starting states.
    Returns : (best_state, best_fitness, per_restart_fitness_list)
    """
    best_state   = None
    best_fitness = float('-inf')
    per_restart  = []

    for _ in range(num_restarts):
        start               = random_state()
        state, fitness, _   = hc_driver(start, demands, variant)
        per_restart.append(fitness)

        if fitness > best_fitness:
            best_fitness = fitness
            best_state   = state

    return (best_state, best_fitness, per_restart)


def zone_to_rowcol(zone):
    """Converts flat zone index to (row, col) in a 6x6 grid."""
    return (zone // 6, zone % 6)


def part_b_run():
    print("\n" + "=" * 60)
    print("PART (b) — Random Restart Hill Climbing (30 restarts)")
    print("Variant chosen: Stochastic HC")
    print("=" * 60)

    best_state, best_fitness, per_restart = rrhc_driver(
        num_restarts=30,
        demands=demands,
        variant='stochastic'
    )

    print(f"Best fitness found : {best_fitness}")
    print(f"Best zones (sorted): {sorted(best_state)}")
    print()
    print("Driver zone assignments (row, col):")
    for zone in sorted(best_state):
        row, col = zone_to_rowcol(zone)
        print(f"  Zone {zone:2d} -> (row={row}, col={col})  demand={demands[zone]}")

    print()
    print("Best fitness per restart:")
    print(per_restart)
    print()
    print(f"Min per-restart fitness : {min(per_restart)}")
    print(f"Max per-restart fitness : {max(per_restart)}")
    avg = sum(per_restart) / len(per_restart)
    print(f"Avg per-restart fitness : {avg:.2f}")



# PART (c) — GENETIC ALGORITHM


def ga_fitness(chromosome, demands):
    """
    Fitness function for GA.
    chromosome : sorted list of 10 unique zone indices
    Returns    : same objective as state_fitness
    """
    return sum(demands[zone] for zone in chromosome) - (SUPPLY_PENALTY * NUM_DRIVERS)


def ordered_crossover(p1, p2):
    """
    Order Crossover (OX) for two parent chromosomes.
    1. Pick a random slice from parent 1 — copy it directly into child.
    2. Fill remaining positions with values from parent 2 in their
       original order, skipping any value already in the child.
    3. Sort the result to maintain canonical chromosome format.
    p1, p2 : sorted lists of 10 unique zone indices
    Returns: sorted list of exactly 10 unique zone indices
    """
    size  = len(p1)                           # always 10
    start = random.randint(0, size - 1)
    end   = random.randint(start + 1, size)   # end is exclusive

    # Copy slice from p1 — fixed segment
    child = p1[start:end]

    # Fill remaining slots from p2 in order, skipping duplicates
    for gene in p2:
        if len(child) == size:
            break                             # stop exactly at 10
        if gene not in child:
            child.append(gene)

    return sorted(child)


def ga_mutate(chromosome, p_m):
    """
    Mutation operator.
    With probability p_m, swap one zone IN the chromosome
    with one zone NOT in the chromosome.
    Guarantees returned chromosome always has exactly 10 unique zones.
    Returns: sorted list of 10 unique zone indices
    """
    if random.random() < p_m:
        chromosome = chromosome[:]                        # copy — don't mutate original
        all_zones  = set(range(GRID_SIZE))
        outside    = list(all_zones - set(chromosome))   # zones not currently placed
        remove_idx = random.randint(0, len(chromosome) - 1)
        add_zone   = random.choice(outside)
        chromosome[remove_idx] = add_zone
        # sorted(set(...)) handles the rare edge case of accidental duplicate
        result = sorted(set(chromosome))
        # If somehow we lost a zone, pad with a random unused one
        while len(result) < NUM_DRIVERS:
            remaining = list(all_zones - set(result))
            result.append(random.choice(remaining))
        return sorted(result[:NUM_DRIVERS])
    return chromosome


def tournament_selection(population, demands, tournament_size=3):
    """
    Selects one individual via tournament selection.
    Randomly picks tournament_size individuals, returns the fittest.
    """
    contestants = random.sample(population, tournament_size)
    return max(contestants, key=lambda c: ga_fitness(c, demands))


def run_driver_ga(pop_size, generations, p_m, demands):
    """
    Full Genetic Algorithm for driver positioning.
    pop_size    : number of chromosomes in population
    generations : number of generations to evolve
    p_m         : mutation probability
    Returns     : (best_chromosome, best_fitness)
    """
    # --- Initialise population ---
    population = [
        sorted(random.sample(range(GRID_SIZE), NUM_DRIVERS))
        for _ in range(pop_size)
    ]

    best_chromosome = max(population, key=lambda c: ga_fitness(c, demands))
    best_fitness    = ga_fitness(best_chromosome, demands)

    for gen in range(generations):
        new_population = []

        # Elitism: carry the best individual forward unchanged
        new_population.append(best_chromosome)

        # Fill rest of new population
        while len(new_population) < pop_size:
            # Select two parents via tournament
            parent1 = tournament_selection(population, demands)
            parent2 = tournament_selection(population, demands)

            # Crossover then mutation
            child = ordered_crossover(parent1, parent2)
            child = ga_mutate(child, p_m)

            # Safety check — discard and regenerate if size wrong
            if len(child) != NUM_DRIVERS:
                child = sorted(random.sample(range(GRID_SIZE), NUM_DRIVERS))

            new_population.append(child)

        population = new_population

        # Track best
        gen_best         = max(population, key=lambda c: ga_fitness(c, demands))
        gen_best_fitness = ga_fitness(gen_best, demands)
        if gen_best_fitness > best_fitness:
            best_fitness    = gen_best_fitness
            best_chromosome = gen_best

    return (best_chromosome, best_fitness)


def part_c_run():
    print("\n" + "=" * 60)
    print("PART (c) — Genetic Algorithm")
    print("pop_size=30, generations=100, p_m=0.1")
    print("=" * 60)

    best_chrom, best_fit = run_driver_ga(
        pop_size=30,
        generations=100,
        p_m=0.1,
        demands=demands
    )

    print(f"\nBest fitness found : {best_fit}")
    print(f"Best chromosome    : {best_chrom}")
    print()
    print("Driver zone assignments (row, col):")
    for zone in best_chrom:
        row, col = zone_to_rowcol(zone)
        print(f"  Zone {zone:2d} -> (row={row}, col={col})  demand={demands[zone]}")



# PART (d) — HEAD-TO-HEAD COMPARISON (20 independent trials)


def compute_stats(results):
    """Computes mean, std deviation, and best from a list of fitness values."""
    n    = len(results)
    mean = sum(results) / n
    variance = sum((x - mean) ** 2 for x in results) / n
    std  = variance ** 0.5
    best = max(results)
    return mean, std, best


def part_d_comparison():
    print("\n" + "=" * 60)
    print("PART (d) — Head-to-Head Comparison: 20 independent trials")
    print("RRHC: 30 restarts | GA: pop=30, gen=100, p_m=0.1")
    print("=" * 60)

    rrhc_results = []
    ga_results   = []

    for trial in range(1, 21):
        # RRHC trial
        _, rrhc_fitness, _ = rrhc_driver(
            num_restarts=30,
            demands=demands,
            variant='stochastic'
        )
        rrhc_results.append(rrhc_fitness)

        # GA trial
        _, ga_fit = run_driver_ga(
            pop_size=30,
            generations=100,
            p_m=0.1,
            demands=demands
        )
        ga_results.append(ga_fit)

        print(f"  Trial {trial:2d}: RRHC = {rrhc_fitness}  |  GA = {ga_fit}")

    # Compute stats
    rrhc_mean, rrhc_std, rrhc_best = compute_stats(rrhc_results)
    ga_mean,   ga_std,   ga_best   = compute_stats(ga_results)

    print()
    print("-" * 60)
    print(f"{'Metric':<25} {'RRHC':>12} {'GA':>12}")
    print("-" * 60)
    print(f"{'Mean best fitness':<25} {rrhc_mean:>12.2f} {ga_mean:>12.2f}")
    print(f"{'Std deviation':<25} {rrhc_std:>12.2f} {ga_std:>12.2f}")
    print(f"{'Best single run':<25} {rrhc_best:>12} {ga_best:>12}")
    print("-" * 60)

    print()
    print("All RRHC results:", rrhc_results)
    print("All GA results  :", ga_results)



if __name__ == "__main__":
    part_a_verification()
    part_b_run()
    part_c_run()
    part_d_comparison()