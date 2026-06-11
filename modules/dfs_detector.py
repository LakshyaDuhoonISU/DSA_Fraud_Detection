"""
dfs_detector.py
===============
Purpose: Perform Depth-First Search (DFS) traversal on the transaction graph.

What is DFS?
------------
DFS is a graph traversal algorithm that:
1. Starts at a given node (account).
2. Explores as deep as possible along one path before backtracking.
3. Keeps track of visited nodes to avoid infinite loops.

Think of it like exploring a maze — you go as far as possible in one
direction, and only backtrack when you reach a dead end.

In our fraud detection context:
  - We start at a bank account (node).
  - We follow transactions (edges) as deep as possible.
  - We record every account visited and the full path taken.
"""


def dfs(graph: dict, start_node: str) -> dict:
    """
    Perform iterative DFS traversal starting from a given account.

    We use an explicit stack (list) to simulate recursion iteratively.
    This avoids Python's recursion limit for large graphs and is easier
    to step through for educational purposes.

    Parameters
    ----------
    graph      : dict   — Adjacency list of the transaction graph
    start_node : str    — The account to start traversal from

    Returns
    -------
    dict with keys:
        'visited'      : set of all accounts visited
        'path'         : list representing the DFS traversal order
        'chain_length' : number of accounts in the traversal path
        'steps'        : list of human-readable step strings for display
    """

    # ── Initialise traversal data structures ──────────────────────────────────

    # 'visited' keeps track of nodes we have already processed so we
    # never visit the same node twice (prevents infinite loops in cycles)
    visited = set()

    # 'path' records the order in which accounts are visited
    path = []

    # 'steps' stores human-readable strings for the step-by-step panel
    steps = []

    # 'stack' is the core DFS data structure (LIFO — Last In, First Out).
    # We push nodes onto the stack and pop from the top.
    # Starting with the initial account already in the stack.
    stack = [(start_node, None)]  # (current_node, came_from_node)

    # ── DFS Main Loop ──────────────────────────────────────────────────────────
    while stack:

        # Pop the top node from the stack (most recently added)
        current_node, came_from = stack.pop()

        # If we've already visited this node, skip it
        # (This can happen when multiple paths lead to the same node)
        if current_node in visited:
            # Show backtracking step if came from somewhere
            if came_from:
                steps.append(f"⤶  Backtracking to **{came_from}** (already visited **{current_node}**)")
            continue

        # Mark the current node as visited
        visited.add(current_node)

        # Record this node in our traversal path
        path.append(current_node)

        # Add a human-readable step for the UI panel
        steps.append(f"→  Visiting **{current_node}**")

        # ── Explore Neighbours ─────────────────────────────────────────────────
        # Get all accounts that the current account sent money to
        neighbours = graph.get(current_node, [])

        # Push neighbours onto the stack in REVERSE order.
        # Why reverse? Because the stack is LIFO, so reversing ensures
        # we visit neighbours in their original order (left to right).
        for neighbour in reversed(neighbours):
            if neighbour not in visited:
                stack.append((neighbour, current_node))
            else:
                # Neighbour already visited — log the backtrack hint
                steps.append(f"⤶  Backtracking from **{current_node}** → **{neighbour}** (already visited)")

    # ── Build and Return Result ────────────────────────────────────────────────
    return {
        "visited": visited,
        "path": path,
        "chain_length": len(path),
        "steps": steps,
    }


def dfs_all_nodes(graph: dict) -> list:
    """
    Run DFS from EVERY node in the graph that has not yet been fully explored.

    This is useful for disconnected graphs where some accounts are not
    reachable from a single starting node.

    Parameters
    ----------
    graph : dict — The full transaction graph (adjacency list)

    Returns
    -------
    list of dfs result dicts, one per connected component
    """

    # Track nodes visited across all DFS runs
    globally_visited = set()

    # Store results for each component
    all_results = []

    for node in graph:
        # Only start a new DFS if this node hasn't been visited yet
        if node not in globally_visited:

            # Run DFS from this unvisited node
            result = dfs(graph, node)

            # Remember which nodes we've now covered
            globally_visited.update(result["visited"])

            # Save this traversal result
            all_results.append(result)

    return all_results
