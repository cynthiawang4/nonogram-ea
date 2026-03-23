import random
import numpy

"""
Nonogram representation and display methods
"""
def representation(population_size=1, grid_size=5):
    """
    Initialize a population of random individuals for a Nonogram puzzle.

    Representation: Each individual is a 2D array of shape (grid_size, grid_size),
    where each cell is either:
      - 0 = empty
      - 1 = filled

    The genotype and phenotype are the same, i.e. the 2D grid directly encodes
    the candidate solution.

    Parameters:
        population_size (int): Number of individuals in the population.
        grid_size (int): Nonogram grid size.

    Returns:
        population (list): Population of individuals, encoded in a numpy.ndarray.
            The numpy array has shape (grid_size, grid_size).
    """

    population = []

    for i in range(population_size):
        # grid_size x grid_size 2D numpy.ndarray
        # Generates 0 or 1 randomly for every cell in the grid
        individual = numpy.random.randint(0, 2, (grid_size, grid_size))
        population.append(individual)

    return population


def generate_nonogram(grid_size=5):
    """
    Generate a random solved Nonogram puzzle.

    A "solved" Nonogram in this case is a randomly filled binary grid together with 
    the row and column clues derived from it. The clues are the numbers corresponding
    to each line, and the grid itself is a randomly generated and filled out nxn 2D array.

    Parameters:
        grid_size (int)

    Returns:
        tuple:
            solution (numpy.ndarray): Target for the EA.
            row_clues (list): Contains lists for the clues for each row.
            col_clues (list): Contains lists for the clues for each column.
    """

    # Initialize the random solution; 
    # this will be the target solution for the EA
    solution = numpy.random.randint(0, 2, (grid_size, grid_size))

    # Store the clues for each row and column
    row_clues = []
    col_clues = []

    for i in range(grid_size):
        row_clues.append(get_clues(solution[i, :]))
        col_clues.append(get_clues(solution[:, i]))

    return solution, row_clues, col_clues


def get_clues(line):
    """
    Derive the row and column clues for each line of a grid configuration.

    Each clue corresponds to one or multiple numbers that represent how
    many consecutive blocks of filled cells there are in any given Nonogram.
    They are read left-to-right for rows and top-to-bottom for columns.
    An empty row or column has the clue [0].

    Parameters:
        line (numpy.ndarray): 1D array of length grid_size, contains a
            binary configuration of filled and/or empty cells relating to a 
            specific row/column of the Nonogram.

    Returns:
        clue (list): Contains ordered lists integer numbers that hint to 
            how many filled blocks there are in the given row/column.
    """

    clue = []
    count = 0

    # Case 1: there are multiple clues
    for cell in line:
        if cell == 1:
            count += 1
        elif count > 0:
            clue.append(count)
            count = 0
            
    # Case 2: there is one clue
    if count > 0:
        clue.append(count)
    
    # Case 3: there are no clues
    if not clue:
        clue.append(0)

    return clue


def visualize(row_clues, col_clues, individual, grid_size=5):
    """
    Display a Nonogram puzzle alongside the clues.

    Symbols:
      ■  filled cell (black)
      □  empty cell (white)

    Parameters:
        row_clues (list): Contains lists for the clues for each row.
        col_clues (list): Contains lists for the clues for each column.
        individual (numpy.ndarray): Nonogram of size grid_size x grid_size.
        grid_size (int)
    """

    # This section is for printing column clues that will be ABOVE the nonogram
    max_col_lines = max(len(clue) for clue in col_clues)  # Max space we will need
    row_label_width = 6  # Space reserved for row clue labels on the left

    # Print each line of the column clues one at a time, and from top->bottom
    for line_idx in range(max_col_lines):
        print(" " * row_label_width, end="")  # Align with the grid symbol

        for clue in col_clues:
            # Shorter clues should be bottom-aligned, 
            # so compute how many blank lines precede them
            offset = max_col_lines - len(clue)

            if line_idx >= offset:
                val = str(clue[line_idx - offset])
            else:
                val = " "

            # Center the value in a 4-char wide field, no newline
            print(f" {val:^3}", end="")

        print()

    # Separator line
    print(" " * row_label_width + "+" + "----" * grid_size + "+")

    # This section will now iterate over each row and print
    # the row clues along with the grid itself
    for r in range(grid_size):
        # We can just print the row clues by joining them for each line
        row_label = " ".join(str(n) for n in row_clues[r])

        # Right-align the clues, within the allotted width
        # and put the border at the end
        print(f"{row_label:>{row_label_width}}|", end="")

        # Iterate over each column in the grid and slot in the
        # associated symbol (0 = □ , 1 = ■ )
        for c in range(grid_size):
            cell = " ■ " if individual[r, c] == 1 else " □ "
            print(f" {cell}", end="")

        print(" |")

    # Bottom border
    print(" " * row_label_width + "+" + "----" * grid_size + "+")
    print()


"""
Helper methods
"""
# Get a column
def get_column(grid, col_index):
    """
    Gets a column given a grid and a column index.

    Parameters:
        grid (numpy.ndarray): Nonogram grid.
        col_index (int): Index of the target column.

    Returns:
        col (numpy.ndarray): Target column of the Nonogram grid.
    """
    col = grid[:, col_index]
    return col


def extract_runs(line):
    """
    Converts a row/column into nonogram-style run lengths,
    i.e. [1, 1, 0, 1, 0] -> [2, 1], [0, 0, 0, 0] -> [0].

    Parameters:
        line (numpy.ndarray): Row or column to convert.
    
    Returns:
        runs (list): Converted run lengths.
    """
    runs = []
    count = 0

    # Count the number of filled in cells in the line
    for cell in line:
        if cell == 1:
            count += 1
        elif count > 0:
            runs.append(count)
            count = 0

    # Add count to run length list if greater than 0
    if count > 0:
        runs.append(count)

    if not runs:
        runs.append(0)

    return runs


def generate_clues_from_grid(grid):
    """
    Generate row and column clues from a known solution grid.

    Parameters:
        grid (numpy.ndarray): Nonogram grid.
    
    Returns:
        row_clues (list): Extracted row clues for the Nonogram.
        col_clues (list): Extracted column clues for the Nonogram.
    """
    n = grid.shape[0]

    row_clues = [extract_runs(grid[i, :]) for i in range(n)]
    col_clues = [extract_runs(grid[:, j]) for j in range(n)]

    return row_clues, col_clues


def line_penalty(candidate_line, target_clue, weight_black=1, weight_group=2, weight_run=2):
    """
    Computes the penalty for one row/column against its target clue.

    Parameters:
        candidate_line (numpy.ndarray): One candidate row/column.
        target_clue (list): Target Nonogram clue for that line.
        weight_black (int): Weight applied to filled-cell count mismatch.
        weight_group (int): Weight applied to clue-group count mismatch.
        weight_run (int): Weight applied to run-length mismatch.
    
    Returns:
        line_penalty (int): Weighted sum combining total filled-cell mismatches,
            mismatches in number of clue groups, and run-length mismatches
            after zero-padding both run lists.
    """
    # Gets all the different nonogram-style run lengths
    candidate_runs = extract_runs(candidate_line)

    # Get the difference in the total number of filled cells
    black_diff = abs(sum(candidate_runs) - sum(target_clue))
    # Get the difference in the number of groups
    group_diff = abs(len(candidate_runs) - len(target_clue))
    
    # Get us the longest clue length between candidate and target,
    # that way we can compare them
    max_len = max(len(candidate_runs), len(target_clue))

    # Pad both the candidate and target list,
    candidate_padded = candidate_runs + [0] * (max_len - len(candidate_runs))
    target_padded = target_clue + [0] * (max_len - len(target_clue))

    # Get difference between the run length
    run_diff = sum(abs(c - t) for c, t in zip(candidate_padded, target_padded))

    # Calculate line penalty
    line_penalty = weight_black * black_diff + weight_group * group_diff + weight_run * run_diff
    return line_penalty


"""
Fitness methods
"""
# Total fitness for the grid
# 0 means all row/column clues match, which is ideal
def fitness(grid, row_clues, col_clues, weight_black=1, weight_group=2, weight_run=2):    
    """
    Computes total Nonogram penalty for an entire candidate grid.
    Lower fitness is better, and a fitness of 0 means all row/column clues
    are matched exactly.

    Parameters:
        grid (numpy.ndarray): Candidate Nonogram grid.
        row_clues (list): Target clues for each row.
        col_clues (list): Target clues for each column.
        weight_black (int): Weight for total filled-cell mismatch.
        weight_group (int): Weight for mismatch in number of groups.
        weight_run (int): Weight for run-length mismatch.

    Returns:
        total_penalty (int): Sum of weighted row and column penalties.
    """
    n = grid.shape[0]
    total_penalty = 0

    # Row penalties
    for i in range(n):
        total_penalty += line_penalty(grid[i, :],row_clues[i],weight_black,weight_group,weight_run)

    # Column penalties
    for j in range(n):
        total_penalty += line_penalty(grid[:, j],col_clues[j],weight_black,weight_group,weight_run)

    return total_penalty


"""
Mutation methods
"""
def mutate(grid, mutation_rate):
    """
    Mutates an individual by flipping the cell from 0 to 1 or 1 to 0,
    depending on the mutation rate.
    
    Params: 
        grid (numpy.ndarray): 2D square array representing a solution.
        mutation_rate (float): value from 0 to 1 representing the chance
            of mutating an individual.
    Returns:
        grid (numpy.ndarray): The grid with one entry mutated (flipped) if
            the mutation rate succeeds, otherwise the same grid unmutated
    """

    # Roll a random number; if greater than mutation rate, mutation does not occur
    if (mutation_rate > random.random()):
        return grid
    
    length, width = grid.shape

    # Choose a random cell to mutate
    cell_to_mutate = (random.randint(0, length-1), random.randint(0, width-1))

    # Change the cell from 0 -> 1 or 1 -> 0
    if (grid[cell_to_mutate[0]][cell_to_mutate[1]] == 1):
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 0
    else:
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 1
        
    return grid


"""
Crossover methods
"""
def crossover(p1, p2):
    """
    Generate one child grid from two parent grids using 2D crossover.

    Parameters:
        p1 (numpy.ndarray): First parent grid.
        p2 (numpy.ndarray): Second parent grid.

    Returns:
        offspring (numpy.ndarray): Child grid created by combining genes from
            both parents.
    """
    # Pick a random crossover point in row and column dimensions
    r = random.randint(0, len(p1)-1)
    c = random.randint(0, len(p1[0])-1)

    child = []

    # Build the child row by row from both parents
    for i in range(len(p1)):
        row = []
        for j in range(len(p1[0])):
            # Take cells from p1 in the top/left region, otherwise from p2
            if i < r or j < c:
                row.append(p1[i][j])
            else:
                row.append(p2[i][j])
        child.append(row)

    offpsring = numpy.array(child)
    return offpsring


"""
Parent selection methods
"""
def tournament_selection(population, fitness, tournament_size, selected_size):
    """
    Selects parents using tournament selection.

    Params: 
        population (list): the list of individuals
        fitness (list): the list of fitness values
        tournament_size (int): the number of competitors per tournament
        mating_pool_size (int): the number of parents to return
    Returns:
        selected (list): the grids selected through the tournament
    """

    selected = []

    # Randomly select fittest individuals from tournaments until mating pool is filled
    while len(selected) < selected_size:
        # Randomly get a number of individuals according to tournament size
        tournament_i = random.sample(range(0, len(population)), tournament_size)
        best_i = tournament_i[0]  # Start with first individual

        # Compare each individual's fitness against each other
        for i in tournament_i[1:]:
            # Lower fitness value is better (less nonogram mistakes)
            if fitness[i] < fitness[best_i]:
                best_i = i
        
        # Keep fittest individual
        selected.append(population[best_i])

    return selected


"""
Survivor selection methods
"""
def plus_selection(population, population_fitness, offspring, offspring_fitness, mu):
    """
    Selects survivors using (mu + lambda) selection.
    This method combines all mu current generation individuals and lambda offspring,
    ranks them, and picks the top mu individuals.

    Parameters:
        population (list): the mu current generation individuals
        population_fitness (list): the mu current generation individuals' fitnesses
        offspring (list): the lambda offspring
        offspring_fitness (list): the lambda offspring's fitnesses
        mu (int): the amount of individuals to keep

    Returns:
        survivors (list): the mu selected individuals
        survivor_fitness (list): the mu selected individuals' fitnesses
    """

    # Combine offspring and parent populations
    combined = population + offspring
    combined_fitness = population_fitness + offspring_fitness

    # Sort combined population by fitness
    ranked = sorted(
        zip(combined, combined_fitness),
        key=lambda x: x[1]
    )

    # Select top mu individuals
    survivors = [ind for ind, _ in ranked[:mu]]
    survivor_fitness = [fit for _, fit in ranked[:mu]]

    return survivors, survivor_fitness


def comma_selection(offspring, offspring_fitness, mu):
    """
    Selects survivors using (mu, lambda) selection.
    This ranks the lambda offspring and picks the top mu individuals.

    Parameters:
        offspring (list): the lambda offspring
        offspring_fitness (list): the lambda offspring's fitnesses
        mu (int): the amount of individuals to keep

    Returns:
        survivors (list): the mu selected individuals
        survivor_fitness (list): the mu selected individuals' fitnesses
    """
    # Sort offspring by fitness
    ranked = sorted(
        zip(offspring, offspring_fitness),
        key=lambda x: x[1]
    )

    # Select top mu individuals
    survivors = [ind for ind, _ in ranked[:mu]]
    survivor_fitness = [fit for _, fit in ranked[:mu]]

    return survivors, survivor_fitness


"""
Main Evolutionary Algorithm loop
"""
def main():
    """
    Driver code to run an Evolutionary Algorithm that will find the
    solution to an n x n Nonogram puzzle, where n = GRID_SIZE.
    """
    GRID_SIZE = 5

    # Initialize random seed
    random.seed()
    numpy.random.seed()

    # Hyperparameters
    population_size = 50  # mu
    offspring_size = 50  # lambda
    max_generations = 10000
    tournament_size = 3
    mutation_rate = random.uniform(0.1, 0.2)

    # Generate a random nonogram to be the target solution
    solution, row_clues, col_clues = generate_nonogram(GRID_SIZE)

    # Initialize a population
    population = representation(population_size=10, grid_size=GRID_SIZE)

    population_fitness = [
        fitness(individual, row_clues, col_clues)
        for individual in population
    ]

    best_index = population_fitness.index(min(population_fitness))
    best_individual = population[best_index].copy()
    best_fitness = population_fitness[best_index]

    # Start our EA Loop
    for generation in range(max_generations):
        print(f"Generation {generation}: best fitness = {best_fitness}")

        # Stop if solved
        if best_fitness == 0:
            print("\nSolved!")
            break

        # Parent selection
        parents = tournament_selection(
            population=population,
            fitness=population_fitness,
            tournament_size=tournament_size,
            selected_size=offspring_size
        )

        # Offspring counter
        offspring = []

        # Start going through each parent 2 at a time
        for i in range(0, len(parents), 2):
            parent1 = parents[i]
            # Handle the case where it wraps around
            parent2 = parents[(i + 1) % len(parents)] 

            # Crossover
            child1 = crossover(parent1, parent2)
            child2 = crossover(parent2, parent1)

            # Mutation
            child1 = mutate(child1, mutation_rate)
            child2 = mutate(child2, mutation_rate)

            offspring.append(child1)

            if len(offspring) < offspring_size:
                offspring.append(child2)

            if len(offspring) >= offspring_size:
                break

        # Get offspring
        offspring_fitness = [
            fitness(individual, row_clues, col_clues)
            for individual in offspring
        ]

        # Survivor selection
        population, population_fitness = comma_selection(
            offspring=offspring,
            offspring_fitness=offspring_fitness,
            mu=population_size
        )

        # Update best individual
        current_best_index = population_fitness.index(min(population_fitness))
        current_best_fitness = population_fitness[current_best_index]
        if current_best_fitness < best_fitness:
            best_fitness = current_best_fitness
            best_individual = population[current_best_index].copy()

        # Print current best indicidual
        print("—" * 40)
        print("CURRENT BEST INDIVIDUAL")
        visualize(row_clues, col_clues, individual=best_individual, grid_size=GRID_SIZE)
        print("—" * 40)

    # Print EA solution
    print("—" * 40)
    print("BEST INDIVIDUAL FOUND")
    print("—" * 40)
    print(f"Best fitness: {best_fitness}")
    print("—" * 40)
    print(f"mutation rate: {mutation_rate}")
    visualize(row_clues, col_clues, individual=best_individual, grid_size=GRID_SIZE)

    # Print target solution
    print("—" * 40)
    print("TARGET SOLUTION")
    print("—" * 40)
    visualize(row_clues, col_clues, individual=solution, grid_size=GRID_SIZE)


if __name__ == "__main__":
    main()
