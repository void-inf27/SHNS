import matplotlib.pyplot as plt
import networkx as nx


def plot_three_states(
    G_before,
    G_failed,
    G_healed,
    pos,
    failed_nodes=None,
    healed_path=None
):
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    plt.subplots_adjust(wspace=0.3)

    node_size = 600
    font_size = 8

    # ---- BEFORE FAILURE ----
    ax = axes[0]
    nx.draw(G_before, pos, ax=ax,
            with_labels=True,
            node_color="lightgray",
            edge_color="gray",
            node_size=node_size,
            font_size=font_size)
    ax.set_title("Before Failure")

    # ---- AFTER FAILURE ----
    ax = axes[1]
    nx.draw(G_failed, pos, ax=ax,
            with_labels=True,
            node_color="lightgray",
            edge_color="gray",
            node_size=node_size,
            font_size=font_size)

    if failed_nodes:
        nx.draw_networkx_nodes(
            G_failed, pos,
            nodelist=failed_nodes,
            node_color="red",
            node_size=800,
            ax=ax
        )

    ax.set_title("After Failure")

    # ---- AFTER HEALING ----
    ax = axes[2]
    nx.draw(G_healed, pos, ax=ax,
            with_labels=True,
            node_color="lightgray",
            edge_color="gray",
            node_size=node_size,
            font_size=font_size)

    if healed_path:
        path_edges = list(zip(healed_path, healed_path[1:]))
        nx.draw_networkx_edges(
            G_healed, pos,
            edgelist=path_edges,
            edge_color="cyan",
            width=3,
            style="dashed",
            ax=ax
        )

    ax.set_title("After Healing")

    fig.suptitle("Self-Healing Network Simulator", fontsize=16)
    plt.show()
