import random
import networkx as nx

def create_network(dim=6, net_type='mesh', seed=None, diagonals='x', **kwargs):
    if net_type == 'mesh':
        return _grid_mesh(dim, diagonals)
    if net_type == 'wsn':
        return _wsn_random_geometric(n=dim*dim, radius=0.25, seed=seed)
    if net_type == 'smallworld':
        return nx.watts_strogatz_graph(n=dim*dim, k=max(2, dim), p=0.25, seed=seed)
    if net_type == 'scale_free':
        return nx.barabasi_albert_graph(n=max(10, dim*dim), m=max(1, dim//2), seed=seed)
    return _grid_mesh(dim, diagonals)

def get_positions(G, net_type='mesh', dim=6, **kwargs):
    if net_type == 'mesh' and all(isinstance(n, tuple) for n in G.nodes()):
        return {n: (n[1], -n[0]) for n in G.nodes()}                  # grid coordinates [web:14]
    if net_type == 'wsn':
        return nx.get_node_attributes(G, 'pos')
    return nx.spring_layout(G, seed=42)

def _grid_mesh(dim, diagonals):
    G = nx.grid_2d_graph(dim, dim)                                    # lattice generator [web:14]
    if diagonals in ('slash', 'x'):
        for i in range(dim-1):
            for j in range(dim-1):
                G.add_edge((i, j), (i+1, j+1))
    if diagonals == 'x':
        for i in range(dim-1):
            for j in range(dim-1):
                G.add_edge((i+1, j), (i, j+1))
    return G

def _wsn_random_geometric(n=100, radius=0.2, seed=None):
    G = nx.random_geometric_graph(n, radius, seed=seed)
    if not nx.is_connected(G):
        comps = list(nx.connected_components(G))
        for i in range(len(comps)-1):
            a = random.choice(list(comps[i]))
            b = random.choice(list(comps[i+1]))
            G.add_edge(a, b)
    return G
