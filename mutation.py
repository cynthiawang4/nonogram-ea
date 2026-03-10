import random
"""
Mutation function, assuming our representation is a 2d grid of zeros and ones can be changed later
"""

def mutate(grid: list[list], mutation_rate: float) -> list[list]:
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
    if (mutation_rate > random.random()):
        return grid
    
    cell_to_mutate = (random.randint(0, len(grid)), random.randint(0, len(grid)))

    if (grid[cell_to_mutate[0]][cell_to_mutate[1]] == 1):
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 0
    else:
        grid[cell_to_mutate[0]][cell_to_mutate[1]] = 1
        
    return grid