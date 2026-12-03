# PS11 Smart Delivery Route Optimization (Group 10): Person 2 hand-off

Person 2's part (Part A, the Local Beam Search core) is done. The only file expected from Person 2 is:

    PS11_Group10.py

The assignment allows only ONE .py file, so the whole team's code ends up in this same file. Person 2's
code is already in it. Person 3 and Person 4 paste their code below it, in this order:

    PS11_Group10.py
      1. header docstring                                   (already there)
      2. Part A - Local Beam Search core (Person 2)          (already there, ends at the "END PART A" line)
      3. Part B - read inputPS11.txt and validate (Person 3) (paste below "END PART A")
      4. Part C - path, cost table and output (Person 4)     (paste below Part B)
      5. main program: if __name__ == "__main__": ...        (last lines of the file)

Part A has no imports, no global state and prints nothing. It does not read files or validate input.

Do not name the .py file designPS11_...: that name is reserved by the PDF for the design document.

The other files in this folder are for the report, not the submission:
- PS11_design_notes_P1_P2.md: PEAS, heuristic and cost analysis, alternate model, worked iteration example (for Person 1)
- PS11_person2_demo_trace.txt: full iteration trace for the sample grid and two test grids (for the report)

## Required file names (from the assignment PDF)

Group id is G010 (the PDF's Gxxx pattern: G + 3-digit group number).

| File | Name |
|---|---|
| Python code (one file only) | PS11_Group10.py (the PDF does not fix this name; this is our choice) |
| Design document (handwritten, scanned, max 4 pages) | designPS11_G010.pdf |
| Test input | inputPS11.txt |
| Test output | outputPS11.txt |
| Contribution sheet | G010_Contribution.xlsx |
| Final zip (all of the above) | G010_A1_PS11_SmartDeliveryRouteOptimization.zip |

G010_Contribution.xlsx must have exactly these column headers:

    Student Registration Number | Name | Percentage of contribution out of 100%

The PDF does not require any particular function names.

## Output wording Person 4 must copy exactly

Marks are deducted for deviating from the PDF's output syntax. For the sample grid:

    Beam Search Result Path:
    (0,0) → (1,0) → (2,0) → (3,0) → (3,1) → (3,2) → (4,2) → (4,3) → (4,4)
    Cost Calculation:
    Move                  Cost
    8 normal moves        8
    0 crowded cells       0
    Additional penalty    0
    Total Cost            8
    Total Number of Moves = 8
    Total Traversal Cost = 8 units

The PDF also asks to show the selected beam states at each iteration with heuristic, accumulated cost and
evaluation value. `format_trace()` produces those lines.

Input: the PDF's sample input shows "Start: (0,0)" and "Goal: (4,4)". Start and Goal must still be found by
scanning the grid, not hardcoded.

## Conventions

- Grid: a list of rows, each row a list of one-character strings, e.g. [['S','_','C'], ...]
- Position: a tuple (row, col). (0,0) is top-left. Same as the sample output in the PDF.
- Cells: S start, G goal, X blocked, C crowded, anything else is a normal free cell.
- Move cost = cost of the cell entered: normal 1, crowded C 1 + 2 = 3, X never entered.
- h(n) Manhattan distance, g(n) accumulated cost, f(n) = g(n) + h(n).
- Ties in f are broken by smaller h, then smaller (row, col).

## Functions in Part A

| Function | Returns |
|---|---|
| `local_beam_search(grid, start, goal, k=2)` | dict, see below. Raises `ValueError` if k is not a positive integer, or start/goal is outside the grid or on an X. |
| `format_trace(trace, show_candidates=False)` | list of text lines: the selected beam states with h(n), g(n), f(n) for every iteration. With `show_candidates=True` it also lists every successor and how many were eliminated. |
| `calculate_h(pos, goal)` | int, Manhattan distance |
| `calculate_g(grid, parent_g, pos)` | int, parent_g + cost of entering pos |
| `step_cost(grid, pos)` | int, 1 or 3 |
| `get_successors(grid, beam, goal, visited)` | (list of BeamState, dict of eliminated counts) |
| `select_beam(successors, k)` | list of the best k BeamState |

`local_beam_search` returns:

| Key | Value |
|---|---|
| `found` | True if G was reached |
| `path` | list of (row, col) from S to G; empty list if not found |
| `cost` | total traversal cost including penalties; None if not found |
| `iterations` | number of iterations run |
| `trace` | per-iteration records; pass to `format_trace` |

Each `BeamState` has `pos`, `g`, `h`, `f` and `path`.

## Example: how Part B / Part C call Part A

After Person 3 has read inputPS11.txt, validated the grid, and found S and G by scanning it:

```python
result = local_beam_search(grid, start, goal, k)

lines = format_trace(result["trace"])          # beam states per iteration
if result["found"]:
    path = result["path"]
    lines.append("Beam Search Result Path:")
    lines.append(" → ".join("(%d,%d)" % p for p in path))
    moves = len(path) - 1
    crowded = sum(1 for p in path[1:] if grid[p[0]][p[1]] == "C")
    # Person 4 builds the cost table from moves, crowded and result["cost"]
else:
    lines.append("Goal not reachable from Start using Local Beam Search (k=%d)." % k)

with open("outputPS11.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
```

Use encoding="utf-8" because the sample output uses the → arrow.

## Expected result on the sample grid

    S _ C _ X
    _ X _ _ _
    _ C X X _
    _ _ _ X _
    X C _ _ G

Path: (0,0) → (1,0) → (2,0) → (3,0) → (3,1) → (3,2) → (4,2) → (4,3) → (4,4)
8 moves, 0 crowded cells, total cost 8. This matches the sample output in the PDF.

Note: Local Beam Search with k=2 is not complete or optimal. On some grids it fails even though a
route exists, or finds a costlier route. Examples are in PS11_design_notes_P1_P2.md.
