"""
graph_builder.py
================
Purpose: Convert CSV transaction data into a graph (adjacency list) representation.

A graph is a data structure where:
  - Nodes  = Bank accounts
  - Edges  = Transactions (directed: sender → receiver)

This module reads a pandas DataFrame and builds an adjacency list.
"""

import pandas as pd


def build_graph(df: pd.DataFrame) -> dict:
    """
    Build a directed graph (adjacency list) from a transaction DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Must have columns: 'sender', 'receiver', 'amount'

    Returns
    -------
    dict
        Adjacency list where each key is an account and the value is
        a list of accounts it sent money to.

        Example:
            {
                "A": ["B"],
                "B": ["C"],
                "C": ["D"]
            }
    """

    # Initialize an empty dictionary that will serve as our adjacency list
    graph = {}

    # Iterate over every row (transaction) in the DataFrame
    for _, row in df.iterrows():

        # Get the sender and receiver from the current row
        sender   = str(row["sender"]).strip()
        receiver = str(row["receiver"]).strip()

        # If the sender is not yet a key in our graph, add it with an empty list
        if sender not in graph:
            graph[sender] = []

        # If the receiver is not yet a key in our graph, add it too
        # This ensures every node appears in the graph, even if it only receives
        if receiver not in graph:
            graph[receiver] = []

        # Add the receiver as a neighbor (outgoing edge) of the sender
        graph[sender].append(receiver)

    return graph


def get_all_accounts(graph: dict) -> list:
    """
    Return a sorted list of all unique account names (nodes) in the graph.

    Parameters
    ----------
    graph : dict
        The adjacency list graph.

    Returns
    -------
    list
        Sorted list of all account names.
    """
    # All keys of the graph are accounts
    return sorted(graph.keys())
