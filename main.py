import networkx as nx
import random

from visualization import plot_three_states


def main():
    # -------- CREATE NETWORK --------
    G = nx.erdos_renyi_graph(n=10, p=0.3)

    # Save original graph
    G_before = G.copy()

    # Node positions (fixed for all states)
    pos = nx.spring_layout(G, seed=42)

    # -------- SIMULATE NODE FAILURE --------
    num_failed = 2
    failed_nodes = random.sample(list(G.nodes()), num_failed)

    G_failed = G.copy()
    G_failed.remove_nodes_from(failed_nodes)

    # -------- SIMULATE HEALING --------
    G_healed = G_failed.copy()

    # Simple healing: reconnect failed nodes randomly
    healed_path = []

    for node in failed_nodes:
        G_healed.add_node(node)
        target = random.choice(list(G_healed.nodes()))
        G_healed.add_edge(node, target)
        healed_path.append(node)
        healed_path.append(target)

    # -------- VISUALIZATION --------
    plot_three_states(
        G_before,
        G_failed,
        G_healed,
        pos,
        failed_nodes=failed_nodes,
        healed_path=healed_path
    )


if __name__ == "__main__":
    main()
