#Shtart heheheehhe
import random
import numpy
from typing import List
import operator

# --- EA Methods ---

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
        # generates 0 or 1 randomly for every cell in the grid
        individual = numpy.random.randint(0, 2, (grid_size, grid_size))
        population.append(individual)

    return population

representation()

# --- Display & Misc. ---
# note: for creating the random nonograms, 
# please see the document for implementation details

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

    # initialize the random solution; 
    # this will be the target solution for the EA
    solution = numpy.random.randint(0, 2, (grid_size, grid_size))

    # store the clues for each row and column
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

    # case 1: there are multiple clues
    for cell in line:
        if cell == 1:
            count += 1
        elif count > 0:
            clue.append(count)
            count = 0
            
    # case 2: there is one clue
    if count > 0:
        clue.append(count)
    
    # case 3: there are no clues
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

    # this section is for printing the column clues that will be ABOVE
    # the nonogram...
    max_col_lines = max(len(clue) for clue in col_clues)  # max space we will need
    row_label_width = 6  # space reserved for row clue labels on the left

    # print each line of the column clues one at a time, and from top->bottom
    for line_idx in range(max_col_lines):
        print(" " * row_label_width, end="")  # align with the grid symbol

        for clue in col_clues:
            # shorter clues should be bottom-aligned, 
            # so compute how many blank lines precede them...
            offset = max_col_lines - len(clue)

            if line_idx >= offset:
                val = str(clue[line_idx - offset])
            else:
                val = " "

            # center the value in a 4-char wide field, no newline
            print(f" {val:^3}", end="")

        print()

    # separator line
    print(" " * row_label_width + "+" + "----" * grid_size + "+")

    # this section will now iterate over each row and print
    # the row clues along with the grid itself...
    for r in range(grid_size):
        # we can just print the row clues by joining them for each line
        row_label = " ".join(str(n) for n in row_clues[r])

        # right-align the clues, within the allotted width
        # and put the border at the end...
        print(f"{row_label:>{row_label_width}}|", end="")

        # iterate over each column in the grid and slot in the
        # associated symbol (0 = □ , 1 = ■ )
        for c in range(grid_size):
            cell = " ■ " if individual[r, c] == 1 else " □ "
            print(f" {cell}", end="")

        print(" |")

    # bottom border
    print(" " * row_label_width + "+" + "----" * grid_size + "+")
    print()

#-----------------------------------------------------------------------------------------------------------------------------

def extract_runs(line) -> List[int]:
    #Convert a row/column into nonogram-style run lengths.

    #so like [1, 1, 0, 1, 0] -> [2, 1], [0, 0, 0, 0]    -> [0]
    runs = []
    count = 0

    for cell in line:
        if cell == 1:
            count += 1
        elif count > 0:
            runs.append(count)
            count = 0

    if count > 0:
        runs.append(count)

    if not runs:
        runs.append(0)

    return runs


#gets line penalty
def line_penalty(candidate_line, target_clue: List[int], weight_black: int = 1, weight_group: int = 2, weight_run: int = 2) -> int:
    #gets all the different nonogram-style run lengths
    candidate_runs = extract_runs(candidate_line)

    # get the difference in the total number of filled cells
    black_diff = abs(sum(candidate_runs) - sum(target_clue))
    # get the difference in the number of groups
    group_diff = abs(len(candidate_runs) - len(target_clue))
    
    # get us the longest clue length between candidate and target, that way we can compare em (i wonder if i should also add a catch fail but eh should be fine, the next part should get rid of that need)
    max_len = max(len(candidate_runs), len(target_clue))

    #pad both the candidate and target list, i mean this does get rid of our need for a catch fail im pretty sure so it should be fine....
    candidate_padded = candidate_runs + [0] * (max_len - len(candidate_runs))
    target_padded = target_clue + [0] * (max_len - len(target_clue))

    #get difference between the run length
    run_diff = sum(abs(c - t) for c, t in zip(candidate_padded, target_padded))

    return (weight_black * black_diff + weight_group * group_diff + weight_run * run_diff)


#get a column
def get_column(grid, col_index):
    return grid[:, col_index]

#Total fitness for the grid. 0 means all row/column clues match but like that's ideal, anything approaching zero is gud
def fitness(grid, row_clues, col_clues, weight_black=1, weight_group=2, weight_run=2):    
    n = grid.shape[0]
    total_penalty = 0

    # row penalties
    for i in range(n):
        total_penalty += line_penalty(grid[i, :],row_clues[i],weight_black,weight_group,weight_run)

    # column penalties
    for j in range(n):
        total_penalty += line_penalty(grid[:, j],col_clues[j],weight_black,weight_group,weight_run)

    return total_penalty

#Generate row and column clues from a known solution grid.
def generate_clues_from_grid(grid):
    n = grid.shape[0]

    row_clues = [extract_runs(grid[i, :]) for i in range(n)]
    col_clues = [extract_runs(grid[:, j]) for j in range(n)]

    return row_clues, col_clues

#-----------------------------------------------------------------------------------------------------------------------------
def mutate(grid: numpy.ndarray, mutation_rate: float) -> list[list]:
    """
    Mutates an individual by flipping the cell from 0 to 1 or 1 to 0, depending on the mutation rate
    Params: 
        grid: 2d square array (grid) representing a solution (genome)
        mutation_rate: float from 0 to 1 representing the chance of mutating an individual
    Returns:
        NewGrid: New 2d square array (grid) with one entry mutated (flipped) 
        if the mutation rate succeeds otherwise returns the same grid unmutated
    """

    # roll a random number, if greater than mutation rate, mutation does not occur
    #I thought its supposed to not occur when mutation rate isn't greater?
    if (mutation_rate > random.random()):
        return grid
    

    length, width = grid.shape

    cell_to_mutate = (random.randint(0, length-1), random.randint(0, width-1))

    if (grid[cell_to_mutate[0]][cell_to_mutate[1]] == 1):
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 0
    else:
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 1
        
    return grid
#-----------------------------------------------------------------------------------------------------------------------------
def crossover(p1, p2):
    r = random.randint(0, len(p1)-1)
    c = random.randint(0, len(p1[0])-1)

    child = []

    for i in range(len(p1)):
        row = []
        for j in range(len(p1[0])):
            if i < r or j < c:
                row.append(p1[i][j])
            else:
                row.append(p2[i][j])
        child.append(row)

    #we're all using numpy array so i've changed this to numpy array
    return numpy.array(child)

#-----------------------------------------------------------------------------------------------------------------------------

"""
Parent selection method using tournament selection
"""
def tournament_selection(population, fitness, tournament_size, selected_size):
    """
    Selects parents using tournament selection.

    Params: 
        population: the list of individuals
        fitness: the list of fitness values
        tournament_size: the number of competitors per tournament
        mating_pool_size: the number of parents to return
    Returns:
        selected: the grids selected through the tournament
    """

    selected = []

    # Randomly select fittest individuals from tournaments until mating pool is filled
    while len(selected) < selected_size:
        # Randomly get a number of individuals according to tournament size
        tournament_i = random.sample(range(0, len(population)), tournament_size)
        best_i = tournament_i[0]  # Start with first individual

        # Compare each individual's fitness against each other
        for i in tournament_i[1:]:
            # Currently assuming that a lower value is better
            # (ie. our fitness function is less nonogram mistakes), can change later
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
        population: the mu current generation individuals
        population_fitness: the mu current generation individuals' fitnesses
        offspring: the lambda offspring
        offspring_fitness: the lambda offspring's fitnesses
        mu: the amount of individuals to keep

    Returns:
        survivors: the mu selected individuals
        survivor_fitness: the mu selected individuals' fitnesses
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
        offspring: the lambda offspring
        offspring_fitness: the lambda offspring's fitnesses
        mu: the amount of individuals to keep

    Returns:
        survivors: the mu selected individuals
        survivor_fitness: the mu selected individuals' fitnesses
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

#-----------------------------------------------------------------------------------------------------------------------------

def main():
    """
    Driver code to run an Evolutionary Algorithm that will find the
    solution to an n x n Nonogram puzzle, where n = GRID_SIZE.
    """
    GRID_SIZE = 5

    # not entirely sure if this is needed,
    # it was used in the 8 queen's problem...
    random.seed()
    numpy.random.seed()

    #as we discussed random integer between 3 to 5
    k = random.randint(3,5)

    population_size = 10      # mu
    offspring_size = 10      # lambda
    max_generations = 1000 #we can change this later
    tournament_size = k
    mutation_rate = random.uniform(0.05, 0.035) #this one uh i kinda forgor i just googled it and it recommended between 0.05-0.35

    # generate a random nonogram to be the target solution
    solution, row_clues, col_clues = generate_nonogram(GRID_SIZE)


    # initialize a population
    population = representation(population_size=10, grid_size=GRID_SIZE)

    # # to-do: change this code to display the found solution of the EA...
    # # right now, it will simply display the first individual of the population
    # print("—" * 40)
    # print("BEST INDIVIDUAL")
    # print("—" * 40)
    # visualize(row_clues, col_clues, individual=population[0], grid_size=GRID_SIZE)
    
    population_fitness = [
        fitness(individual, row_clues, col_clues)
        for individual in population
    ]

    best_index = population_fitness.index(min(population_fitness))
    best_individual = population[best_index].copy()
    best_fitness = population_fitness[best_index]

    #Start our EA Loop
    for generation in range(max_generations):
        print(f"Generation {generation}: best fitness = {best_fitness}")

        # stop if solved, lowkey tho ive done a few and it's never actually gotten it to 0
        if best_fitness == 0:
            print("\nSolved!")
            break

        # parent selection
        parents = tournament_selection(
            population=population,
            fitness=population_fitness,
            tournament_size=tournament_size,
            selected_size=offspring_size
        )

        #offspring counter, heh
        offspring = []

        #we start going through each parents at 2 a time
        for i in range(0, len(parents), 2):
            parent1 = parents[i]
            #this is in the event it wraps around, this lowkey fcked me up the first few times lol
            parent2 = parents[(i + 1) % len(parents)] 

            #crossover, i actually dont know if doing it (parent1, parent2) and (parent2, parent1) is the right way 
            #or it should be both the same. It doesn't seem like anythings wrong here but like its an ez fix if it is
            child1 = crossover(parent1, parent2)
            child2 = crossover(parent2, parent1)

            #MUTATE DAT SHIT AOPSDMCPASOCMAOPXMCOPASKDOPWADKWAOPDMAOPSMOPCAMXOPCMOPA 
            child1 = mutate(child1, mutation_rate)
            child2 = mutate(child2, mutation_rate)

            offspring.append(child1)

            if len(offspring) < offspring_size:
                offspring.append(child2)
                
            #Like the code works just fine without this especially cuz with our current parameters the math seems to work 
            #out just fine but like i've added it just in case, this should make our code work regardless of param
            if len(offspring) >= offspring_size:
                break

        #get de offspring
        offspring_fitness = [
            fitness(individual, row_clues, col_clues)
            for individual in offspring
        ]

        #shourvivour calculations
        population, population_fitness = comma_selection(
            #population=population,
            #population_fitness=population_fitness,
            offspring=offspring,
            offspring_fitness=offspring_fitness,
            mu=population_size
        )

        # update best individual
        current_best_index = population_fitness.index(min(population_fitness))
        current_best_fitness = population_fitness[current_best_index]
        if current_best_fitness < best_fitness:
            best_fitness = current_best_fitness
            best_individual = population[current_best_index].copy()
        print("—" * 40)
        print("CURRENT BEST INDIVIDUAL")
        visualize(row_clues, col_clues, individual=best_individual, grid_size=GRID_SIZE)
        print("—" * 40)

    print("—" * 40)
    print("BEST INDIVIDUAL FOUND")
    print("—" * 40)
    print(f"Best fitness: {best_fitness}")
    print("—" * 40)
    print(f"mutation rate: {mutation_rate}")
    visualize(row_clues, col_clues, individual=best_individual, grid_size=GRID_SIZE)
    print("—" * 40)
    print("TARGET SOLUTION")
    print("—" * 40)
    visualize(row_clues, col_clues, individual=solution, grid_size=GRID_SIZE)
if __name__ == "__main__":
    main()
        
    