import random



# Chromosome : list of 6 tuples [(room_idx, slot_idx), ...]
#   room_idx  in {0, 1, 2}   →  R1, R2, R3
#   slot_idx  in {0, 1, 2, 3} → T1, T2, T3, T4
#
# Total search space = (3 × 4)^6 = 12^6 = 2 985 984 possible chromosomes

# PART (a) — REPRESENTATION AND FITNESS


def random_chromosome():
    """
    Generate a random-format chromosome.
    Each of the 6 courses is assigned an independently chosen
    (room_idx, slot_idx) pair drawn uniformly at random.

    Returns
    -------
    list[tuple[int, int]] : 6-element list of (room_idx, slot_idx)
    """
    return [(random.randint(0, 2), random.randint(0, 3)) for _ in range(6)]


def count_conflicts(chromosome):
    """
    Count the number of conflicting course-pairs.
    A conflict occurs when two distinct courses share the same
    (room_idx, slot_idx) — i.e. same room AND same time slot.
    Each such pair contributes exactly 1 to the conflict count.

    Parameters
    ----------
    chromosome : list[tuple[int, int]]

    Returns
    -------
    int : total number of conflicting pairs
    """
    conflicts = 0
    for i in range(len(chromosome)):
        for j in range(i + 1, len(chromosome)):
            if chromosome[i] == chromosome[j]:
                conflicts += 1
    return conflicts


def fitness(chromosome):
    """
    Fitness function: f = 100 - (10 × conflicts).
    A conflict-free schedule achieves the maximum fitness of 100.

    Parameters
    ----------
    chromosome : list[tuple[int, int]]

    Returns
    -------
    int : fitness value
    """
    return 100 - 10 * count_conflicts(chromosome)


def part_a():
    print("=" * 72)
    print("PART (a) — Random Chromosomes, Conflict Counts, Fitness Values")
    print("=" * 72)
    print(f"\n  {'#':<4} {'Chromosome  (Room, Slot) per course C1 … C6':<50}"
          f"{'Conflicts':>10} {'Fitness':>8}")
    print("  " + "─" * 72)

    for i in range(5):
        chrom     = random_chromosome()
        conflicts = count_conflicts(chrom)
        fit       = fitness(chrom)
        pretty    = "  ".join(f"(R{r+1},T{s+1})" for r, s in chrom)
        print(f"  {i+1:<4} {pretty:<50} {conflicts:>10} {fit:>8}")

    print("  " + "─" * 72)
    print()
    print("  Legend  :  each tuple = (Room, TimeSlot) for courses C1..C6")
    print("  Conflict:  two courses share the SAME room AND the SAME time slot")
    print("  Fitness :  100 − (10 × conflicts).  Conflict-free ⟹ fitness = 100")



# PART (b) — CROSSOVER, REPAIR, MUTATION


def crossover(p1, p2, point):
    """
    Standard single-point crossover at the given cut point.
    Genes [0 .. point-1] are taken from p1;
    genes [point .. 5]   are taken from p2.
    The resulting children may contain conflicts.

    Parameters
    ----------
    p1, p2 : list[tuple[int, int]]  parent chromosomes (length 6)
    point  : int                    cut point in [1, 5]

    Returns
    -------
    (child1, child2) : tuple of two new chromosomes (lists)
    """
    child1 = p1[:point] + p2[point:]
    child2 = p2[:point] + p1[point:]
    return child1, child2


def repair(chromosome):
    """
    Post-crossover repair.
    Scans for any course that shares its (room, slot) with an earlier course;
    reassigns it to a randomly chosen conflict-free slot.
    If no conflict-free slot is available (impossible here since 12 > 6,
    but handled defensively), assigns randomly from all 12 slots.
    Repeats until the chromosome is fully conflict-free.

    Parameters
    ----------
    chromosome : list[tuple[int, int]]

    Returns
    -------
    list[tuple[int, int]] : repaired copy (original is NOT modified)
    """
    all_slots = [(r, s) for r in range(3) for s in range(4)]   # 12 slots
    chrom     = list(chromosome)
    changed   = True
    while changed:
        changed = False
        for i in range(len(chrom)):
            for j in range(i):
                if chrom[i] == chrom[j]:
                    used   = {chrom[k] for k in range(len(chrom)) if k != i}
                    free   = [slot for slot in all_slots if slot not in used]
                    chrom[i] = random.choice(free) if free else random.choice(all_slots)
                    changed = True
                    break
    return chrom


def mutate(chromosome, p_m):
    """
    Per-gene mutation.
    Each gene is replaced with probability p_m by a freshly drawn
    random (room_idx, slot_idx) pair.

    Parameters
    ----------
    chromosome : list[tuple[int, int]]
    p_m        : float   per-gene mutation probability in [0, 1]

    Returns
    -------
    list[tuple[int, int]] : mutated copy (original is NOT modified)
    """
    return [
        (random.randint(0, 2), random.randint(0, 3))
        if random.random() < p_m else gene
        for gene in chromosome
    ]


def part_b():
    print()
    print("=" * 72)
    print("PART (b) — Crossover, Repair, and Mutation")
    print("=" * 72)

    # ── (i) Single-point crossover demo 
    # Parents are hand-chosen to guarantee a conflict in Child 1:
    #   C1 gets (R1,T1) from P1; C4 gets (R1,T1) from P2  →  conflict in C1.
    print()
    print("  ── (i) Single-Point Crossover Demo ──")

    parent1 = [(0, 0), (1, 1), (2, 2), (1, 3), (0, 2), (2, 3)]
    parent2 = [(2, 1), (0, 3), (1, 2), (0, 0), (2, 3), (1, 0)]
    point   = 3

    p1_str = "  ".join(f"(R{r+1},T{s+1})" for r, s in parent1)
    p2_str = "  ".join(f"(R{r+1},T{s+1})" for r, s in parent2)
    print(f"\n  Parent 1 : {p1_str}")
    print(f"             conflicts = {count_conflicts(parent1)}   "
          f"fitness = {fitness(parent1)}")
    print(f"\n  Parent 2 : {p2_str}")
    print(f"             conflicts = {count_conflicts(parent2)}   "
          f"fitness = {fitness(parent2)}")
    print(f"\n  Cut point : after gene index {point - 1}  "
          f"(genes 0..{point-1} from P1,  genes {point}..5 from P2)")

    child1, child2 = crossover(parent1, parent2, point)
    c1_str = "  ".join(f"(R{r+1},T{s+1})" for r, s in child1)
    c2_str = "  ".join(f"(R{r+1},T{s+1})" for r, s in child2)
    print(f"\n  Child 1  : {c1_str}")
    print(f"             conflicts = {count_conflicts(child1)}   "
          f"fitness = {fitness(child1)}")
    print(f"             *** C1 and C4 both got (R1,T1) → conflict introduced ***")
    print(f"\n  Child 2  : {c2_str}")
    print(f"             conflicts = {count_conflicts(child2)}   "
          f"fitness = {fitness(child2)}")

    # ── (ii) Repair demo ─────────────────────────────────────────────────────
    print()
    print("  ── (ii) Repair Demo ──")
    conflicting = [(0, 0), (0, 0), (0, 0), (1, 1), (1, 1), (2, 2)]
    conf_str    = "  ".join(f"(R{r+1},T{s+1})" for r, s in conflicting)
    print(f"\n  Before repair : {conf_str}")
    print(f"  Conflicts      : {count_conflicts(conflicting)}")
    print(f"  Fitness        : {fitness(conflicting)}")

    repaired = repair(conflicting)
    rep_str  = "  ".join(f"(R{r+1},T{s+1})" for r, s in repaired)
    print(f"\n  After  repair  : {rep_str}")
    print(f"  Conflicts      : {count_conflicts(repaired)}")
    print(f"  Fitness        : {fitness(repaired)}")

    # ── (iii) Mutation demo 
    print()
    print("  ── (iii) Mutation Demo ──")
    base     = [(0, 0), (1, 1), (2, 2), (0, 3), (1, 2), (2, 1)]
    base_str = "  ".join(f"(R{r+1},T{s+1})" for r, s in base)
    mutated  = mutate(base, p_m=0.4)
    mut_str  = "  ".join(f"(R{r+1},T{s+1})" for r, s in mutated)
    print(f"\n  Original : {base_str}")
    print(f"             conflicts = {count_conflicts(base)}   "
          f"fitness = {fitness(base)}")
    print(f"\n  Mutated  : {mut_str}  (p_m = 0.4)")
    print(f"             conflicts = {count_conflicts(mutated)}   "
          f"fitness = {fitness(mutated)}")
    print(f"\n  Note: mutation randomly reassigns each gene with probability 0.4.")
    print(f"        The mutated chromosome may introduce new conflicts but maintains")
    print(f"        genetic diversity to avoid premature convergence.")

# PART (c) — FULL SCHEDULING GA


def tournament_select(population, k=2):
    """
    Tournament selection.
    Randomly sample k individuals from the population without replacement
    and return the one with the highest fitness.

    Parameters
    ----------
    population : list of chromosomes
    k          : int  tournament size (default = 2 as specified)

    Returns
    -------
    chromosome : the winner of the tournament
    """
    candidates = random.sample(population, k)
    return max(candidates, key=fitness)


def run_scheduling_ga(pop_size, generations, p_m):
    """
    Full Genetic Algorithm for the Course Scheduling Problem.

    Operators
    ---------
    Selection   : tournament selection, tournament size = 2
    Crossover   : single-point crossover with random cut point in [1, 5]
    Repair      : applied to every child immediately after crossover
    Mutation    : per-gene (probability p_m) applied after repair
    Elitism     : the single best individual is carried into the next generation

    Parameters
    ----------
    pop_size    : int    population size
    generations : int    number of generations to run
    p_m         : float  per-gene mutation probability

    Returns
    -------
    best_chromosome  : list[tuple[int, int]]
    best_fitness     : int
    fitness_history  : list[int]  best fitness per generation
    solution_gen     : int or None  first generation where fitness == 100
    """
    # Initialise population with random chromosomes (no repair on initial pop)
    population      = [random_chromosome() for _ in range(pop_size)]
    fitness_history = []
    solution_gen    = None
    best_chromosome = None
    best_fitness    = -9999

    for gen in range(1, generations + 1):

        # Evaluate current generation
        fits         = [fitness(ind) for ind in population]
        gen_best_idx = fits.index(max(fits))
        gen_best_fit = fits[gen_best_idx]
        gen_best_ind = population[gen_best_idx]

        fitness_history.append(gen_best_fit)

        # Update all-time best
        if gen_best_fit > best_fitness:
            best_fitness    = gen_best_fit
            best_chromosome = gen_best_ind[:]

        # Record first generation a conflict-free solution appears
        if gen_best_fit == 100 and solution_gen is None:
            solution_gen = gen

        # Build the next generation
        next_gen = [gen_best_ind[:]]    # elitism: carry forward the best

        while len(next_gen) < pop_size:
            # Selection
            p1 = tournament_select(population)
            p2 = tournament_select(population)

            # Crossover
            point  = random.randint(1, 5)
            c1, c2 = crossover(p1, p2, point)

            # Repair
            c1 = repair(c1)
            c2 = repair(c2)

            # Mutation
            c1 = mutate(c1, p_m)
            c2 = mutate(c2, p_m)

            next_gen.append(c1)
            if len(next_gen) < pop_size:
                next_gen.append(c2)

        population = next_gen

    return best_chromosome, best_fitness, fitness_history, solution_gen


def part_c():
    print()
    print("=" * 72)
    print("PART (c) — Full Scheduling GA")
    print("  pop_size = 20  |  generations = 50  |  p_m = 0.1  |  "
          "tournament_size = 2")
    print("=" * 72)

    best_schedule, best_fit, gen_history, solution_gen = run_scheduling_ga(
        pop_size=20, generations=50, p_m=0.1
    )

    # Per-generation table
    print(f"\n  {'Gen':>5}  {'Best Fitness':>13}  {'Conflicts':>10}")
    print("  " + "─" * 34)
    for gen, fit_val in enumerate(gen_history, 1):
        conflicts = (100 - fit_val) // 10
        marker    = "  ← solution found" if (solution_gen == gen) else ""
        print(f"  {gen:>5}  {fit_val:>13}  {conflicts:>10}{marker}")
    print("  " + "─" * 34)

    # Best schedule table
    print(f"\n  Best schedule found:")
    print("  " + "─" * 34)
    print(f"  {'Course':<10} {'Room':<6}  {'Time Slot'}")
    print("  " + "─" * 34)
    for i, (r, s) in enumerate(best_schedule):
        print(f"  C{i + 1:<9} R{r + 1:<6}  T{s + 1}")
    print("  " + "─" * 34)
    print(f"  Conflicts : {count_conflicts(best_schedule)}")
    print(f"  Fitness   : {best_fit}")

    if solution_gen is not None:
        print(f"\n  Solution found at generation {solution_gen}: {best_schedule}")
    else:
        print(f"\n  No conflict-free solution found within {len(gen_history)} generations.")
        print(f"  Best fitness achieved: {best_fit}")




def main():
    part_a()
    part_b()
    part_c()


if __name__ == "__main__":
    main()