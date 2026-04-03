import random

# The "map" for our search. index 0 is State 1, value is the height/fitness.
# landscape[0]=f(1)=4, landscape[10]=f(11)=16 (the goal)
landscape = [4, 9, 6, 11, 8, 15, 10, 7, 13, 5, 16, 12]

def first_choice_hc(landscape, start):
    """
    Standard Hill Climbing: always looks Left first.
    Moves as soon as it finds anything taller. 
    1-indexed for the states, but 0-indexed for the list.
    """
    current = start          
    path = [current]         

    while True:
        idx = current - 1    
        moved = False        

        # Rule: Check Left first. 
        if current > 1:      
            left_state = current - 1
            if landscape[left_state - 1] > landscape[idx]:   
                current = left_state
                path.append(current)
                moved = True

        # If Left was a bust, try Right.
        if not moved and current < 12:   
            right_state = current + 1
            if landscape[right_state - 1] > landscape[idx]:  
                current = right_state
                path.append(current)
                moved = True

        # Nowhere left to go? We are stuck (local max).
        if not moved:
            break

    return (path, current)


def stochastic_hc(landscape, start):
    """
    Picks a random move from all possible "upward" steps.
    Basically scans both sides and flips a coin if both are better.
    """
    current = start
    path = [current]

    while True:
        idx = current - 1
        uphill = []          # store potential moves here

        # Look Left...
        if current > 1:
            left_state = current - 1
            if landscape[left_state - 1] > landscape[idx]:
                uphill.append(left_state)
        
        # Look Right...
        if current < 12:
            right_state = current + 1
            if landscape[right_state - 1] > landscape[idx]:
                uphill.append(right_state)

        # If the list is empty, we've peaked.
        if not uphill:
            break

        # Pick a winner at random from the better neighbors
        current = random.choice(uphill)
        path.append(current)

    return (path, current)


def part_b_fifty_runs(landscape):
    print("\n--- Part (b): Running Stochastic 50x from State 4 ---")

    count_11    = 0   # Goal reached
    count_local = 0   # Stuck elsewhere

    for _ in range(50):
        _, terminal = stochastic_hc(landscape, 4)
        if terminal == 11:
            count_11 += 1
        else:
            count_local += 1

    print(f"Success (State 11): {count_11}/50  = {count_11/50*100:.1f}%")
    print(f"Failed (Stuck):      {count_local}/50  = {count_local/50*100:.1f}%")

def first_choice_hc_plateau(landscape, start):
    """
    Standard HC but with a "plateau sensor."
    Won't move sideways yet, just flags if it's stuck on a flat spot.
    """
    current = start
    path    = [current]

    while True:
        idx   = current - 1
        moved = False

        if current > 1:
            left = current - 1
            if landscape[left - 1] > landscape[idx]:
                current = left
                path.append(current)
                moved = True

        if not moved and current < 12:
            right = current + 1
            if landscape[right - 1] > landscape[idx]:
                current = right
                path.append(current)
                moved = True

        # If we can't go up, check if we're on a flat ridge.
        if not moved:
            equal_neighbours = []
            if current > 1  and landscape[current - 2] == landscape[idx]:
                equal_neighbours.append(current - 1)
            if current < 12 and landscape[current]     == landscape[idx]:
                equal_neighbours.append(current + 1)

            if equal_neighbours:
                print(f"  [PLATEAU!] FC stopped at {current} (f={landscape[idx]}). Neighbors {equal_neighbours} are the same height.")
            break   

    return (path, current)

def stochastic_hc_plateau(landscape, start):
    """
    Stochastic version of the plateau sensor.
    """
    current = start
    path    = [current]

    while True:
        idx    = current - 1
        uphill = []

        if current > 1:
            left = current - 1
            if landscape[left - 1] > landscape[idx]:
                uphill.append(left)

        if current < 12:
            right = current + 1
            if landscape[right - 1] > landscape[idx]:
                uphill.append(right)

        if not uphill:
            equal_neighbours = []
            if current > 1  and landscape[current - 2] == landscape[idx]:
                equal_neighbours.append(current - 1)
            if current < 12 and landscape[current]     == landscape[idx]:
                equal_neighbours.append(current + 1)

            if equal_neighbours:
                print(f"  [PLATEAU!] SC stopped at {current} (f={landscape[idx]}). Neighbors {equal_neighbours} are the same height.")
            break

        current = random.choice(uphill)
        path.append(current)

    return (path, current)

def first_choice_hc_sideways(landscape, start, max_sideways=10):
    """
    HC variant that allows walking across plateaus. 
    Cap at 10 moves to prevent infinite loops on flat ground.
    """
    current        = start
    path           = [current]
    sideways_count = 0     

    while True:
        idx   = current - 1
        moved = False

        # Try Left. If it's better, take it. If it's equal, check the sideways budget.
        if current > 1:
            left   = current - 1
            l_val  = landscape[left - 1]
            c_val  = landscape[idx]

            if l_val > c_val:                          
                current = left
                path.append(current)
                moved = True
            elif l_val == c_val and sideways_count < max_sideways:
                current = left                         
                path.append(current)
                sideways_count += 1
                moved = True

        # Try Right if Left didn't result in a move.
        if not moved and current < 12:
            right  = current + 1
            r_val  = landscape[right - 1]
            c_val  = landscape[idx]

            if r_val > c_val:
                current = right
                path.append(current)
                moved = True
            elif r_val == c_val and sideways_count < max_sideways:
                current = right
                path.append(current)
                sideways_count += 1
                moved = True

        if not moved:
            break

    return (path, current)

def stochastic_hc_sideways(landscape, start, max_sideways=10):
    """
    Stochastic walk with sideways moves. 
    Prioritizes uphill. Only walks flat if there's no upward path.
    """
    current        = start
    path           = [current]
    sideways_count = 0

    while True:
        idx    = current - 1
        uphill = []
        equal  = []

        # Scan for uphill vs equal spots
        if current > 1:
            left  = current - 1
            l_val = landscape[left - 1]
            if   l_val > landscape[idx]: uphill.append(left)
            elif l_val == landscape[idx]: equal.append(left)

        if current < 12:
            right = current + 1
            r_val = landscape[right - 1]
            if   r_val > landscape[idx]: uphill.append(right)
            elif r_val == landscape[idx]: equal.append(right)

        if uphill:
            # Always go up if possible
            current = random.choice(uphill)
            path.append(current)

        elif equal and sideways_count < max_sideways:
            # If flat, move only if budget remains
            current = random.choice(equal)
            path.append(current)
            sideways_count += 1

        else:
            # Truly reached a peak or ran out of sideways energy
            break

    return (path, current)

def part_c_plateau_run(landscape_plateau):
    print("\n" + "="*75)
    print("Part (c): Testing Plateaus (no sideways moves allowed)")
    print("Flat area at states 5, 6, and 7")
    print("="*75)
    print(f"{'Start':<6} {'Algorithm':<15} {'Path Trace':<40} {'End':^10} {'Steps':>5}")
    print("-"*78)

    stuck_fc = 0
    stuck_sc = 0

    for start in range(1, 13):
        path_fc, term_fc = first_choice_hc_plateau(landscape_plateau, start)
        path_sc, term_sc = stochastic_hc_plateau(landscape_plateau, start)

        # Track how often we died on the flat ground (5, 6, 7)
        if term_fc in [5, 6, 7]: stuck_fc += 1
        if term_sc in [5, 6, 7]: stuck_sc += 1

        print(f"{start:<6} {'First-Choice':<15} {' -> '.join(map(str,path_fc)):<40} {term_fc:^10} {len(path_fc)-1:>5}")
        print(f"{start:<6} {'Stochastic':<15} {' -> '.join(map(str,path_sc)):<40} {term_sc:^10} {len(path_sc)-1:>5}")
        print()

    print(f"Stuck on Plateau - First Choice: {stuck_fc}/12")
    print(f"Stuck on Plateau - Stochastic:   {stuck_sc}/12")

def part_c_sideways_run(landscape_plateau):
    print("\n" + "="*75)
    print("Part (c): Testing Sideways Moves (Max 10)")
    print("="*75)
    print(f"{'Start':<6} {'Algorithm':<15} {'Path Trace':<40} {'End':^10} {'Steps':>5}")
    print("-"*78)

    success_fc = 0
    success_sc = 0

    for start in range(1, 13):
        path_fc, term_fc = first_choice_hc_sideways(landscape_plateau, start)
        path_sc, term_sc = stochastic_hc_sideways(landscape_plateau, start)

        if term_fc == 11: success_fc += 1
        if term_sc == 11: success_sc += 1

        print(f"{start:<6} {'FC+Sideways':<15} {' -> '.join(map(str,path_fc)):<40} {term_fc:^10} {len(path_fc)-1:>5}")
        print(f"{start:<6} {'SC+Sideways':<15} {' -> '.join(map(str,path_sc)):<40} {term_sc:^10} {len(path_sc)-1:>5}")
        print()

    print(f"Success Rate (Target 11) - FC Sideways: {success_fc}/12")
    print(f"Success Rate (Target 11) - SC Sideways: {success_sc}/12")


def main():
    # Setup our two test landscapes
    orig_landscape = [4, 9, 6, 11, 8, 15, 10, 7, 13, 5, 16, 12]
    flat_landscape = [4, 9, 6, 11, 15, 15, 15,  7, 13,  5, 16, 12]

    print("PART (A): Basic HC on Original Landscape")
    print(f"{'Start':<6} {'Algorithm':<15} {'Path':<35} {'End':^10} {'Steps':>5}")
    print("-" * 75)
    for start in range(1, 13):
        path_fc, term_fc = first_choice_hc(orig_landscape, start)
        path_sc, term_sc = stochastic_hc(orig_landscape, start)
        print(f"{start:<6} {'First-Choice':<15} {' -> '.join(map(str,path_fc)):<35} {term_fc:^10} {len(path_fc)-1:>5}")
        print(f"{start:<6} {'Stochastic':<15} {' -> '.join(map(str,path_sc)):<35} {term_sc:^10} {len(path_sc)-1:>5}")
        print()

    # Run the other experiment blocks
    part_b_fifty_runs(orig_landscape)
    part_c_plateau_run(flat_landscape)
    part_c_sideways_run(flat_landscape)


if __name__ == "__main__":
    main()