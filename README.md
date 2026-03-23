# CISC 455 Project: Using an EA to solve Nonograms

Our implementation of an Evolutionary Algorithm (EA) used to solve "nonogram" logic puzzles. Nonograms are grid puzzles where the goal is to fill in certain cells of the empty grid, depending on numerical clues that are listed along each column and row of the grid. Our work evolves candidate solutions over a number of generations to find the correct configuration of the nonogram grid in alignment with the numerical clues.

## Requirements

Our code runs in Python, and the only dependency required is NumPy, which can be installed with:

```bash
pip install numpy
```

## Usage

You can run the program simply with:

```bash
python main.py
```

## EA Components

### Representation

Each individual in the population is a `grid_size × grid_size` NumPy nd-array of 0s and 1s, where 1 = filled cell and 0 = empty cell. The grid directly encodes the candidate solution (genotype = phenotype).

---

### Fitness

Fitness is a penalty score, i.e. 0 means a perfect solution, and higher numbers indicate less candidate fitness. The penalty is computed by comparing the run-length encoding of each row and column in the candidate grid against the target clues. Three weighted factors contribute to the penalty for each line:

- `weight_black` : Mismatch in the total filled-cell count
- `weight_group` : Mismatch in number of clue groups
- `weight_run` : Mismatch in individual run lengths

---

### EA Loop (Parent Selection, Variation, Replacement)

| Step | Component                    | Description                                                                                                                                                                                             |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.   | **Parent Selection**   | Tournament selection picks parents from the current population. A random subset of individuals compete, and the fittest (lowest penalty) wins.                                                          |
| 2.   | **Crossover**          | Pairs of parents are combined using 2D crossover, i.e. a random `(row, col)` split point is chosen, and the child takes cells from parent 1 in the top-left region and from parent 2 everywhere else. |
| 3.   | **Mutation**           | Each child has a chance (randomly sampled between 10%–20%) to have one randomly chosen cell flipped.                                                                                                   |
| 4.   | **Survivor Selection** | `(mu, lambda)` selection is used, so only offspring survive into the next generation (the parent population is replaced entirely), and the top `mu` offspring by fitness are kept.                  |

Repeat until a solution is found, or for 10,000 generations max!

## Hyperparameters

| Parameter               | Default Value            |
| ----------------------- | ------------------------ |
| Grid size               | 5 × 5                   |
| Population size (mu)    | 50                       |
| Offspring size (lambda) | 50                       |
| Max generations         | 10,000                   |
| Tournament size         | 3                        |
| Mutation rate           | Random in `[0.1, 0.2]` |

## Output

The output of our EA is a visualization of the best solution that is found, along with the target solution for comparision. We also show a visualization of how the best candidate solution develops during each generation.
