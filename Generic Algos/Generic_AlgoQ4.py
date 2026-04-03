import random


# (a) Core GA Component Functions


def decode(chromosome):
    """Converts a 4-bit binary list to an integer x."""
    x = 0
    for bit in chromosome:
        x = x * 2 + bit
    return x


def fitness(chromosome):
    """Returns f(x) = -x^2 + 14x + 5 for the given chromosome."""
    x = decode(chromosome)
    return -x**2 + 14*x + 5


def roulette_select(population):
    """
    Selects one individual using fitness-proportionate (roulette wheel) selection.
    Uses random.random() for the spin.
    """
    fitnesses = [fitness(ind) for ind in population]
    total = sum(fitnesses)
    spin = random.random() * total
    cumulative = 0
    for ind, f in zip(population, fitnesses):
        cumulative += f
        if spin <= cumulative:
            return ind
    return population[-1]  # fallback


def single_point_crossover(parent1, parent2, point):
    """
    Returns two offspring chromosomes after crossover at the given bit position.
    'point' is the index after which the split occurs (1-indexed cut position).
    """
    offspring1 = parent1[:point] + parent2[point:]
    offspring2 = parent2[:point] + parent1[point:]
    return offspring1, offspring2


def mutate(chromosome, p_m):
    """
    Applies bit-flip mutation to each bit independently with probability p_m.
    """
    mutated = []
    for bit in chromosome:
        if random.random() < p_m:
            mutated.append(1 - bit)  # flip the bit
        else:
            mutated.append(bit)
    return mutated



# (b) Complete run_ga() Function

def run_ga(pop_size, num_generations, p_m, elitism, verbose=False):
    """
    Runs a complete Genetic Algorithm.

    Parameters:
        pop_size        : number of chromosomes in the population
        num_generations : how many generations to evolve
        p_m             : per-bit mutation probability
        elitism         : if True, the best individual survives unchanged
        verbose         : if True, prints generation-by-generation table

    Returns:
        A list of (generation, best_fitness, best_x) tuples, one per generation.
    """

    # ── Initialise random population 
    population = []
    for _ in range(pop_size):
        chromosome = [random.randint(0, 1) for _ in range(4)]
        population.append(chromosome)

    history = []  # stores (generation, best_fitness, best_x)

    for gen in range(1, num_generations + 1):

        # Evaluate current population 
        fitnesses = [fitness(ind) for ind in population]
        best_idx  = fitnesses.index(max(fitnesses))
        best_ind  = population[best_idx]
        best_fit  = fitnesses[best_idx]
        best_x    = decode(best_ind)

        # Print generation table (only when verbose=True) 
        if verbose:
            print(f"\n{'─'*68}")
            print(f"  Generation {gen}")
            print(f"{'─'*68}")
            print(f"  {'#':<4} {'Chromosome':<20} {'x':>4} {'f(x)':>6}  {'Note'}")
            print(f"  {'─'*60}")
            for i, (ind, fit) in enumerate(zip(population, fitnesses)):
                note = "<-- best" if i == best_idx else ""
                print(f"  {i+1:<4} {str(ind):<20} {decode(ind):>4} {fit:>6}  {note}")
            print(f"\n  >> Best this generation:  chromosome={best_ind},"
                  f"  x={best_x},  f(x)={best_fit}")

        history.append((gen, best_fit, best_x))

        #Build next generation
        new_population = []

        # Elitism: carry best individual forward unchanged
        if elitism:
            new_population.append(best_ind[:])  # deep copy

        # Fill the rest of the new population
        while len(new_population) < pop_size:
            # Select two parents via roulette wheel
            parent1 = roulette_select(population)
            parent2 = roulette_select(population)

            # Random single-point crossover (cut point in 1..3)
            point = random.randint(1, 3)
            offspring1, offspring2 = single_point_crossover(parent1, parent2, point)

            # Mutation
            offspring1 = mutate(offspring1, p_m)
            offspring2 = mutate(offspring2, p_m)

            new_population.append(offspring1)
            if len(new_population) < pop_size:
                new_population.append(offspring2)

        population = new_population

    return history




def main():

    # ── Part (a): Test each function in isolation 

    test_chromosomes = [
        [0, 1, 1, 0],
        [1, 0, 0, 1],
        [1, 1, 0, 0],
        [0, 0, 1, 1],
    ]

    print("=" * 55)
    print("  Testing decode() and fitness()")
    print("=" * 55)
    print(f"{'Chromosome':<20} {'x (decoded)':>12} {'f(x)':>8}")
    print("-" * 55)
    for chrom in test_chromosomes:
        x = decode(chrom)
        f = fitness(chrom)
        print(f"{str(chrom):<20} {x:>12} {f:>8}")

    print()
    print("=" * 55)
    print("  Testing single_point_crossover()")
    print("=" * 55)
    p1, p2 = [0, 1, 1, 0], [1, 0, 0, 1]
    for point in [1, 2, 3]:
        o1, o2 = single_point_crossover(p1, p2, point)
        print(f"  Parents : {p1}  x  {p2}   |  cut after bit {point}")
        print(f"  Offspring1: {o1}   Offspring2: {o2}")
        print()

    print("=" * 55)
    print("  Testing mutate()  (p_m = 0.0 and p_m = 1.0)")
    print("=" * 55)
    chrom = [0, 1, 1, 0]
    print(f"  Original chromosome : {chrom}")
    random.seed(42)
    print(f"  p_m=0.0 (no mutation): {mutate(chrom, 0.0)}")
    print(f"  p_m=1.0 (all flipped): {mutate(chrom, 1.0)}")

    print()
    print("=" * 55)
    print("  Testing roulette_select()  (seed=0, 10 draws)")
    print("=" * 55)
    random.seed(0)
    population = test_chromosomes[:]
    print("  Population fitness values:")
    for ind in population:
        print(f"    {ind}  ->  x={decode(ind)},  f(x)={fitness(ind)}")
    print()
    counts = {}
    for _ in range(10):
        selected = roulette_select(population)
        key = str(selected)
        counts[key] = counts.get(key, 0) + 1
    print("  Selection counts over 10 draws:")
    for k, v in counts.items():
        print(f"    {k} selected {v} time(s)")
    print()
    print("  (Higher-fitness individuals are selected more often.)")
    print("=" * 55)

    # ── Part (b): Full GA run with generation-by-generation table 

    print("\n")
    print("=" * 68)
    print("  Q4(b)  GA Run:  pop_size=4 | generations=10 | p_m=0.1 | elitism=False")
    print("=" * 68)

    random.seed(7)  # fixed seed for reproducibility
    results = run_ga(pop_size=4, num_generations=10, p_m=0.1,
                     elitism=False, verbose=True)

    print("\n")
    print("=" * 68)
    print("  Summary Table  —  Best Individual Per Generation")
    print("=" * 68)
    print(f"  {'Gen':>4}  {'Best Fitness':>13}  {'Best x':>7}")
    print(f"  {'─'*36}")
    for gen, best_fit, best_x in results:
        marker = "  <-- TRUE OPTIMUM" if best_x == 7 else ""
        print(f"  {gen:>4}  {best_fit:>13}  {best_x:>7}{marker}")
    print("=" * 68)

    # ── Part (c): Controlled Experiments

    TRIALS         = 30
    POP_SIZE       = 4
    NUM_GENS       = 20
    P_M            = 0.1
    FITNESS_THRESH = 50   # threshold used for "avg gens to first reach f >= 50"

    # ── Experiment 1: Elitism=False vs Elitism=True, 30 trials each ───────

    print("\n")
    print("=" * 68)
    print("  Q4(c) Experiment 1 — Elitism=False vs Elitism=True")
    print(f"  pop_size={POP_SIZE} | generations={NUM_GENS} | p_m={P_M} | trials={TRIALS}")
    print("=" * 68)

    for elitism_flag in [False, True]:
        label = "Elitism=True " if elitism_flag else "Elitism=False"
        best_fitness_list    = []
        found_optimum_count  = 0
        gens_to_thresh_list  = []

        for trial in range(TRIALS):
            random.seed(trial)   # different seed per trial, fully reproducible
            history = run_ga(POP_SIZE, NUM_GENS, P_M,
                             elitism=elitism_flag, verbose=False)

            # Best fitness reached across all generations in this trial
            best_fit_in_run = max(bf for _, bf, _ in history)
            best_fitness_list.append(best_fit_in_run)

            # Did this trial ever find x=7 (true optimum, f=54)?
            if any(bx == 7 for _, _, bx in history):
                found_optimum_count += 1

            # First generation where best fitness >= FITNESS_THRESH
            for gen, bf, _ in history:
                if bf >= FITNESS_THRESH:
                    gens_to_thresh_list.append(gen)
                    break

        avg_best       = sum(best_fitness_list) / TRIALS
        avg_gen_thresh = (sum(gens_to_thresh_list) / len(gens_to_thresh_list)
                          if gens_to_thresh_list else float('nan'))

        print(f"\n  [{label}]")
        print(f"  {'─'*52}")
        print(f"  Average best fitness (over {TRIALS} trials)    : {avg_best:.2f}")
        print(f"  Runs that found x=7 (true optimum)            : "
              f"{found_optimum_count} / {TRIALS}")
        if gens_to_thresh_list:
            print(f"  Avg generations to first reach f >= {FITNESS_THRESH}         : "
                  f"{avg_gen_thresh:.2f}")
        else:
            print(f"  Avg generations to first reach f >= {FITNESS_THRESH}         : N/A")

    # ── Experiment 2: Mutation Rate Sweep, 30 trials each 

    print("\n")
    print("=" * 68)
    print("  Q4(c) Experiment 2 — Mutation Rate Sweep  (elitism=False)")
    print(f"  pop_size={POP_SIZE} | generations={NUM_GENS} | trials={TRIALS}")
    print("=" * 68)
    print(f"\n  {'Mutation Rate (p_m)':<24} {'Avg Best Fitness':>18}")
    print(f"  {'─'*44}")

    for p_m_val in [0.01, 0.1, 0.3, 0.5]:
        best_fitness_list = []
        for trial in range(TRIALS):
            random.seed(trial)
            history = run_ga(POP_SIZE, NUM_GENS, p_m_val,
                             elitism=False, verbose=False)
            best_fitness_list.append(max(bf for _, bf, _ in history))
        avg_best = sum(best_fitness_list) / TRIALS
        print(f"  {p_m_val:<24} {avg_best:>18.2f}")

    print(f"  {'─'*44}")
    print()


if __name__ == "__main__":
    main()