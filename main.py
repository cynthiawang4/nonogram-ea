import random
import numpy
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

    # generate a random nonogram to be the target solution
    solution, row_clues, col_clues = generate_nonogram(GRID_SIZE)

    print("—" * 40)
    print("TARGET SOLUTION")
    print("—" * 40)
    visualize(row_clues, col_clues, individual=solution, grid_size=GRID_SIZE)

    # initialize a population
    population = representation(population_size=10, grid_size=GRID_SIZE)

    # to-do: change this code to display the found solution of the EA...
    # right now, it will simply display the first individual of the population
    print("—" * 40)
    print("BEST INDIVIDUAL")
    print("—" * 40)
    visualize(row_clues, col_clues, individual=population[0], grid_size=GRID_SIZE)


if __name__ == "__main__":
    main()
    