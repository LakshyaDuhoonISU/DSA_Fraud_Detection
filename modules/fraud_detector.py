"""
fraud_detector.py
=================
Purpose: Apply fraud detection rules to identify suspicious transaction patterns.

Rules Implemented
-----------------
Rule 1 — Long Transaction Chain
    If a DFS traversal path has more than 5 accounts, it's suspicious.
    Reason: Money laundering often involves "layering" through many accounts.

Rule 2 — Circular Transactions (Cycles)
    If money travels back to an account it already visited, it's a cycle.
    Reason: Funds returning to the source account indicate money laundering rings.

Rule 3 — Risk Score
    Each finding is assigned a numeric risk score:
        Long Chain → +40 points
        Cycle      → +50 points
    If total risk score > 70 → FRAUD ALERT is generated.
"""

from modules.dfs_detector import dfs

# ── Thresholds ──────────────────────────────────────────────────────────────────
LONG_CHAIN_THRESHOLD   = 5   # Path length above this is suspicious
LONG_CHAIN_SCORE       = 40  # Risk points added for a long chain
CYCLE_SCORE            = 50  # Risk points added for each cycle
FRAUD_RISK_THRESHOLD   = 70  # Score above this triggers a FRAUD ALERT


def detect_long_chain(path: list) -> dict | None:
    """
    Detect if a DFS traversal path is suspiciously long.

    A "long chain" means money passed through too many accounts before
    reaching its destination — a common money laundering technique called
    "layering."

    Parameters
    ----------
    path : list — List of account names in traversal order

    Returns
    -------
    dict with finding details, or None if no issue found
    """

    # Check if the path exceeds our safe threshold
    if len(path) > LONG_CHAIN_THRESHOLD:
        return {
            "fraud_type"  : "Long Transaction Chain",
            "chain"       : path,
            "risk_score"  : LONG_CHAIN_SCORE,
            "reason"      : (
                f"Transaction chain of length {len(path)} exceeds the safe "
                f"threshold of {LONG_CHAIN_THRESHOLD} accounts. "
                "This may indicate layering or mule account usage."
            ),
        }

    # Path is within safe limits — no finding
    return None


def detect_cycle(graph: dict) -> list:
    """
    Detect all cycles (circular transactions) in the graph using DFS.

    A cycle means money eventually returns to an account it started from.
    We detect cycles by tracking a 'recursion stack' — nodes currently
    on the active DFS path. If we encounter a node that's already on the
    recursion stack, we've found a cycle.

    Parameters
    ----------
    graph : dict — Adjacency list of the transaction graph

    Returns
    -------
    list of dicts, one per detected cycle
    """

    # Tracks nodes we have fully explored (no need to revisit)
    fully_visited = set()

    # Tracks nodes currently in the active DFS path (recursion stack)
    # This is the KEY to cycle detection — a node in rec_stack means
    # we can reach it again from itself → cycle!
    rec_stack = set()

    # Store nodes that are part of a cycle
    cycle_nodes = set()

    # All detected cycles are stored here
    findings = []

    def dfs_cycle(node: str, path: list):
        """
        Inner recursive DFS function for cycle detection.

        Parameters
        ----------
        node : str   — Current account being explored
        path : list  — Current active traversal path (recursion stack path)
        """

        # Mark this node as visited and add it to the recursion stack
        fully_visited.add(node)
        rec_stack.add(node)
        path.append(node)   # Track the path we're currently on

        # Explore all neighbours (accounts this node sent money to)
        for neighbour in graph.get(node, []):

            if neighbour not in fully_visited:
                # Neighbour not yet visited — recurse deeper
                dfs_cycle(neighbour, path)

            elif neighbour in rec_stack:
                # ── CYCLE DETECTED ──────────────────────────────────────────
                # 'neighbour' is already in our active path, so we've looped back!
                # Find where the cycle starts in our current path
                cycle_start_index = path.index(neighbour)

                # Extract the cycle portion of the path
                cycle_path = path[cycle_start_index:] + [neighbour]

                # Only record this cycle if we haven't logged these nodes before
                cycle_key = frozenset(cycle_path)
                if cycle_key not in cycle_nodes:
                    cycle_nodes.add(cycle_key)
                    findings.append({
                        "fraud_type" : "Circular Transaction (Cycle)",
                        "chain"      : cycle_path,
                        "risk_score" : CYCLE_SCORE,
                        "reason"     : (
                            f"Money returned to account '{neighbour}' forming a cycle: "
                            f"{' → '.join(cycle_path)}. "
                            "This strongly indicates a money laundering ring."
                        ),
                    })

        # Done exploring this node — remove from recursion stack and path
        rec_stack.discard(node)
        path.pop()

    # Run cycle-detection DFS from every unvisited node
    for node in graph:
        if node not in fully_visited:
            dfs_cycle(node, [])

    return findings


def calculate_risk_score(findings: list) -> int:
    """
    Calculate the total risk score from all fraud findings.

    Parameters
    ----------
    findings : list — List of finding dicts returned by detect_* functions

    Returns
    -------
    int — Sum of all individual risk scores
    """

    # Sum up the 'risk_score' field from every finding
    total_score = sum(finding.get("risk_score", 0) for finding in findings)
    return total_score


def analyze_fraud(graph: dict) -> dict:
    """
    Run the full fraud analysis pipeline on the given graph.

    Steps:
        1. Run DFS from every node to find all traversal paths.
        2. Check each path for long chain violations.
        3. Check the whole graph for cycles.
        4. Calculate total risk score.
        5. Return a summary of all findings.

    Parameters
    ----------
    graph : dict — Adjacency list of the transaction graph

    Returns
    -------
    dict with keys:
        'findings'     : list of individual fraud finding dicts
        'total_score'  : combined risk score
        'is_fraud'     : True if risk score exceeds FRAUD_RISK_THRESHOLD
        'dfs_results'  : list of DFS traversal results (one per start node)
    """

    all_findings   = []
    all_dfs_results = []

    # ── Step 1 & 2: Run DFS from each node, check for long chains ──────────────
    globally_visited = set()

    for start_node in graph:
        # Only start a fresh DFS from nodes not yet covered
        if start_node not in globally_visited:

            # Run DFS and collect traversal info
            result = dfs(graph, start_node)
            all_dfs_results.append({"start": start_node, **result})
            globally_visited.update(result["visited"])

            # Apply Rule 1: Long Chain check on this DFS path
            long_chain_finding = detect_long_chain(result["path"])
            if long_chain_finding:
                all_findings.append(long_chain_finding)

    # ── Step 3: Check for cycles across the entire graph ───────────────────────
    cycle_findings = detect_cycle(graph)
    all_findings.extend(cycle_findings)

    # ── Step 4: Calculate total risk score ─────────────────────────────────────
    total_score = calculate_risk_score(all_findings)

    # ── Step 5: Return complete analysis summary ────────────────────────────────
    return {
        "findings"    : all_findings,
        "total_score" : total_score,
        "is_fraud"    : total_score > FRAUD_RISK_THRESHOLD,
        "dfs_results" : all_dfs_results,
    }
