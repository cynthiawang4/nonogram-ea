import random
from typing import List
import numpy

#format should be like this
#Grid = List[List[int]]
#ClueList = List[List[int]]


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

