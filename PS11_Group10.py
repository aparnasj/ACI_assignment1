"""
PS11 - Smart Delivery Route Optimization Agent
Local Beam Search (k = 2) - Person 2: core search logic (Part A)

Building the single PS11_Group10.py
------------------------------------
This file is the start of PS11_Group10.py. Part B (input parsing and
validation) and Part C (path, cost and display) go below the "END PART A"
marker, and the main program block goes at the very end. Part A needs no
imports and has no global state.

Conventions used by Part A (Part B / Part C should keep to these)
  * The grid is a list of rows; each row is a list of one-character strings.
  * A position is a tuple (row, col). (0,0) is the top-left cell, row grows
    downward, col grows to the right. This matches the sample output, where
    (0,0) -> (1,0) is a move Down.
  * Cell symbols:  'S' start, 'G' goal, 'X' blocked, 'C' crowded,
                   '_' (or a space / '.') normal free cell.
  * Cost of a move = cost of the cell being ENTERED:
        normal cell (also S and G) -> 1
        crowded cell 'C'           -> 1 + 2 (penalty) = 3
        blocked cell 'X'           -> move not allowed
  * h(n) = |x_goal - x_n| + |y_goal - y_n|   (Manhattan distance)
  * g(n) = accumulated cost from S to n along the state's own path
  * f(n) = g(n) + h(n)

Part A does NOT read files, validate input or locate S and G. The caller
(Part B) finds S and G by scanning the grid and passes them in, so nothing is
hardcoded here.
"""

# ============================ BEGIN PART A ==================================
# Local Beam Search core: successor generation, h / g / f, beam selection,
# and the per-iteration trace.

# Movement order is fixed so that results are reproducible.
MOVES = (("Up", -1, 0), ("Down", 1, 0), ("Left", 0, -1), ("Right", 0, 1))

BLOCKED_CELL = "X"
CROWDED_CELL = "C"
NORMAL_MOVE_COST = 1
CROWDED_PENALTY = 2


class BeamState:
    """One state of the search: a grid position plus the path that reached it.

    Each beam state keeps its own path, so the final route can be read off
    the state that reaches the goal (Part C uses state.path).
    """

    def __init__(self, pos, g, h, path, move=None):
        self.pos = pos            # (row, col)
        self.g = g                # accumulated traversal cost from S
        self.h = h                # Manhattan distance to G
        self.f = g + h            # evaluation value
        self.path = path          # list of (row, col) from S to pos
        self.move = move          # move that produced this state (Up/Down/...)

    def sort_key(self):
        """Consistent tie-break: smaller f, then smaller h, then smaller
        (row, col). Smaller h is preferred because that state is closer
        to the goal for the same total estimate."""
        return (self.f, self.h, self.pos)

    def __repr__(self):
        return "%s g=%d h=%d f=%d" % (self.pos, self.g, self.h, self.f)


def calculate_h(pos, goal):
    """Heuristic h(n): Manhattan distance |xg - xn| + |yg - yn|."""
    return abs(goal[0] - pos[0]) + abs(goal[1] - pos[1])


def step_cost(grid, pos):
    """Cost of entering the cell at pos: 1 for a normal cell, 1 + 2 = 3 for a
    crowded cell 'C'. Blocked cells are never entered (see is_blocked)."""
    if grid[pos[0]][pos[1]] == CROWDED_CELL:
        return NORMAL_MOVE_COST + CROWDED_PENALTY
    return NORMAL_MOVE_COST


def calculate_g(grid, parent_g, pos):
    """Accumulated cost g(n) = g(parent) + cost of entering pos."""
    return parent_g + step_cost(grid, pos)


def is_inside(grid, pos):
    """True if pos lies inside the grid."""
    return 0 <= pos[0] < len(grid) and 0 <= pos[1] < len(grid[pos[0]])


def is_blocked(grid, pos):
    """True if pos is an obstacle 'X'."""
    return grid[pos[0]][pos[1]] == BLOCKED_CELL


def get_successors(grid, beam, goal, visited):
    """Generate the successors of every state in the current beam.

    Moves are Up, Down, Left, Right (no diagonals). A successor is dropped if
      * it is outside the grid,
      * it is a blocked cell 'X',
      * its position was already visited (it was in an earlier beam),
      * it is a duplicate of a successor generated in this same iteration
        (two beam states reaching the same cell). The copy with the better
        (f, h, parent position) key is kept.

    Returns (successors, eliminated) where successors is a list of BeamState
    and eliminated is a dict of counts used for the trace.
    """
    best_by_pos = {}
    eliminated = {"blocked": 0, "visited": 0, "duplicate": 0}

    for state in beam:
        for move_name, dr, dc in MOVES:
            pos = (state.pos[0] + dr, state.pos[1] + dc)
            if not is_inside(grid, pos):
                continue
            if is_blocked(grid, pos):
                eliminated["blocked"] += 1
                continue
            if pos in visited:
                eliminated["visited"] += 1
                continue
            g = calculate_g(grid, state.g, pos)
            h = calculate_h(pos, goal)
            child = BeamState(pos, g, h, state.path + [pos], move_name)
            if pos in best_by_pos:
                eliminated["duplicate"] += 1
                kept = best_by_pos[pos]
                # keep the cheaper copy; on a tie keep the earlier parent
                if (child.f, child.h, child.path[-2]) < (kept.f, kept.h, kept.path[-2]):
                    best_by_pos[pos] = child
            else:
                best_by_pos[pos] = child

    return list(best_by_pos.values()), eliminated


def select_beam(successors, k):
    """Keep the k states with the smallest f(n). Ties are broken by smaller
    h(n), then by smaller (row, col), so the result is always the same."""
    return sorted(successors, key=BeamState.sort_key)[:k]


def local_beam_search(grid, start, goal, k=2):
    """Run Local Beam Search from start to goal with beam width k.

    The search starts with the single state S. In every iteration it
    generates the successors of all beam states, removes blocked, visited and
    duplicate states, and keeps the best k by f(n). It stops when the goal
    enters the beam (success) or when no successors are left (failure).

    Because only k states are kept and discarded states are never revisited,
    the search can fail even when a route exists, and the route it finds is
    not guaranteed to be the cheapest. That is the expected trade-off of
    Local Beam Search (low memory) against A* (optimal, more memory).

    Returns a dict:
      found       True if G was reached
      path        list of (row, col) from S to G (empty if not found)
      cost        total traversal cost of the path (None if not found)
      iterations  number of iterations run
      trace       list of per-iteration records (see format_trace)
    """
    # Defensive checks (Part B validates input first; these stop a bad call
    # from producing a wrong answer instead of a clear error).
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("Beam width k must be a positive integer, got %r" % (k,))
    for name, pos in (("Start", start), ("Goal", goal)):
        if pos is None or not is_inside(grid, pos):
            raise ValueError("%s position %r is not inside the grid" % (name, pos))
        if is_blocked(grid, pos):
            raise ValueError("%s position %r is a blocked cell" % (name, pos))

    h0 = calculate_h(start, goal)
    beam = [BeamState(start, 0, h0, [start])]
    visited = {start}
    trace = [{"iteration": 0, "candidates": list(beam), "beam": list(beam),
              "eliminated": {"blocked": 0, "visited": 0, "duplicate": 0}}]

    if start == goal:
        return {"found": True, "path": [start], "cost": 0,
                "iterations": 0, "trace": trace}

    iteration = 0
    while beam:
        iteration += 1
        successors, eliminated = get_successors(grid, beam, goal, visited)
        candidates = sorted(successors, key=BeamState.sort_key)
        beam = select_beam(successors, k)
        for state in beam:
            visited.add(state.pos)
        trace.append({"iteration": iteration, "candidates": candidates,
                      "beam": list(beam), "eliminated": eliminated})

        for state in beam:
            if state.pos == goal:
                return {"found": True, "path": state.path, "cost": state.g,
                        "iterations": iteration, "trace": trace}

    return {"found": False, "path": [], "cost": None,
            "iterations": iteration, "trace": trace}


def format_trace(trace, show_candidates=False):
    """Return the iteration trace as a list of text lines.

    For every iteration it lists the selected beam states with h(n), g(n)
    and f(n). With show_candidates=True it also lists every successor that
    was generated and how many were eliminated (useful for the report).
    """
    lines = []
    for rec in trace:
        lines.append("Iteration %d:" % rec["iteration"])
        if show_candidates and rec["iteration"] > 0:
            el = rec["eliminated"]
            lines.append("  Eliminated: blocked=%d, visited=%d, duplicate=%d"
                         % (el["blocked"], el["visited"], el["duplicate"]))
            selected = set(s.pos for s in rec["beam"])
            lines.append("  Candidates (sorted by f, then h, then position):")
            for s in rec["candidates"]:
                mark = "selected" if s.pos in selected else "dropped"
                lines.append("    %-7s h=%-2d g=%-2d f=%-2d %s"
                             % (str(s.pos), s.h, s.g, s.f, mark))
        if rec["beam"]:
            lines.append("  Selected beam states:")
            for s in rec["beam"]:
                lines.append("    State %-7s h(n)=%-2d g(n)=%-2d f(n)=%d"
                             % (str(s.pos), s.h, s.g, s.f))
        else:
            lines.append("  No successors left. Beam is empty.")
    return lines

# ============================= END PART A ===================================
