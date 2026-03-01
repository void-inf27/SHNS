import math
import random
import networkx as nx

class HealingEngine:
    def __init__(self, G):
        self.G = G.copy()
        self.failed_nodes = set()
        self.failed_edges = set()
        self.pheromone = {}

    def inject_failures(self, nodes=None, edges=None):
        nodes = nodes or []
        edges = edges or []
        for n in nodes:
            if self.G.has_node(n):
                self.failed_nodes.add(n)
        for u, v in edges:
            if self.G.has_edge(u, v):
                self.failed_edges.add((u, v))
                self.failed_edges.add((v, u))

    def _is_available_edge(self, u, v):
        return (u not in self.failed_nodes and
                v not in self.failed_nodes and
                (u, v) not in self.failed_edges)

    def _available_subgraph(self):
        H = nx.Graph()
        for n, data in self.G.nodes(data=True):
            if n not in self.failed_nodes:
                H.add_node(n, **data)
        for u, v in self.G.edges():
            if self._is_available_edge(u, v):
                H.add_edge(u, v)
        return H

    def heal_path(self, source, target, method='shortest', **kwargs):
        if method == 'shortest':
            return self._shortest_path(source, target)                # single-source path API [web:53]
        if method.upper() == 'ACO':
            return self._aco_path(source, target, **kwargs)
        return None

    def _shortest_path(self, source, target):
        H = self._available_subgraph()
        try:
            return nx.shortest_path(H, source, target)                # falls back if blocked [web:53]
        except (nx.NodeNotFound, nx.NetworkXNoPath):
            return None

    def _aco_path(self, source, target, n_ants=60, n_iterations=30,
                  evaporation=0.35, alpha=1.0, beta=2.0,
                  q_const=100.0, random_seed=None):
        rnd = random.Random(random_seed)
        H = self._available_subgraph()
        if not (H.has_node(source) and H.has_node(target)) or not nx.has_path(H, source, target):
            return None

        # initialize pheromone on both directions
        self.pheromone = {}
        for u, v in H.edges():
            self.pheromone[(u, v)] = 1.0
            self.pheromone[(v, u)] = 1.0

        def heuristic(u, v):
            pu = H.nodes[u].get('pos')
            pv = H.nodes[v].get('pos')
            if pu is None or pv is None:
                return 1.0
            dx, dy = pu[0] - pv[0], pu[1] - pv[1]
            d = (dx*dx + dy*dy) ** 0.5
            return 1.0 / (d + 1e-6)

        best_path, best_len = None, float('inf')

        for _ in range(n_iterations):
            paths = []
            for _k in range(n_ants):
                p = self._construct_ant_path(H, source, target, heuristic, alpha, beta, rnd)
                if p:
                    paths.append(p)
                    if len(p) < best_len:
                        best_len, best_path = len(p), p

            # evaporate
            for k in list(self.pheromone.keys()):
                self.pheromone[k] *= (1.0 - evaporation)

            # reinforce
            for p in paths:
                contrib = q_const / len(p)
                for u, v in zip(p[:-1], p[1:]):
                    self.pheromone[(u, v)] = self.pheromone.get((u, v), 0.0) + contrib
                    self.pheromone[(v, u)] = self.pheromone.get((v, u), 0.0) + contrib

        return best_path

    def _construct_ant_path(self, H, source, target, heuristic, alpha, beta, rnd):
        current = source
        visited = {source}
        path = [source]
        max_steps = len(H) + 5

        for _ in range(max_steps):
            if current == target:
                return path
            neighbors = [v for v in H.neighbors(current) if v not in visited]
            if not neighbors:
                neighbors = list(H.neighbors(current))
                if not neighbors:
                    return None
            weights = []
            for v in neighbors:
                tau = self.pheromone.get((current, v), 1.0)
                eta = heuristic(current, v)
                weights.append(max(1e-12, (tau ** alpha) * (eta ** beta)))
            s = sum(weights)
            probs = [w / s for w in weights]
            r = rnd.random()
            acc = 0.0
            choice = neighbors[-1]
            for v, p in zip(neighbors, probs):
                acc += p
                if r <= acc:
                    choice = v
                    break
            path.append(choice)
            visited.add(choice)
            current = choice
        return None
