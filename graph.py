# graph.py - the Graph class from the AI301 sections (Lab 3 and Lab 4)
#
# The museum is always a weighted, directed graph, so this is the lab class without the
# unweighted and undirected cases. A path is a list of (node, cost) pairs, as in Lab 4's UCS.
#
# Lab 3's BFS and DFS and Lab 4's UCS are the same loop; only the way a path is taken out of
# lst changes (Lecture 3: the general search). Greedy and A* (Lecture 4) are UCS with another
# sort key. DLS and IDS (Lecture 3) are DFS with a depth limit.
#
# Every search returns: path (a list of nodes, or None), its cost, the explored nodes, and
# the frontier (the last node of each path still in lst), so the X-ray goggles can show them.
# A failed search returns None instead of raise Exception("Search Failed !"), because the labs
# do not teach try/except.


class Graph:
    def __init__(self):
        self.__graph = {}
        self.__heuristic = {}

    def add_vertex(self, vertex):
        if vertex not in self.__graph.keys():
            self.__graph[vertex] = []

    def add_edge(self, vertex_1, vertex_2, weight):
        self.__graph[vertex_1].append((vertex_2, weight))

    def get_graph(self):
        return self.__graph

    def set_heuristic(self, heuristic):
        self.__heuristic = heuristic          # a dict {node: h(node)} for Greedy and A*

    #________________________________________________________________________________________________________
    def BFS(self, goal, start):
        return self.__search(goal, start, None, False)

    def DFS(self, goal, start):
        return self.__search(goal, start, None, True)

    def UCS(self, goal, start):
        return self.__search(goal, start, self.__g, False)

    def GREEDY(self, goal, start):
        return self.__search(goal, start, self.__h, False)

    def A_STAR(self, goal, start):
        return self.__search(goal, start, self.__f, False)

    # the sort keys: the cost, then the node name to break ties (like Lab 4's __path_cost)
    def __g(self, path):
        return sum(map(lambda x: x[1], path)), path[-1][0]

    def __h(self, path):
        return self.__heuristic[path[-1][0]], path[-1][0]

    def __f(self, path):
        return sum(map(lambda x: x[1], path)) + self.__heuristic[path[-1][0]], path[-1][0]

    #________________________________________________________________________________________________________
    def __search(self, goal, start, key, lifo):
        lst = [[(start, 0)]]
        visited = []
        while lst:
            if key != None:
                lst.sort(key=key)                 # UCS, Greedy, A*: the smallest key first
            if lifo:
                current_path = lst.pop()          # DFS: LIFO
            else:
                current_path = lst.pop(0)         # BFS, UCS, Greedy, A*: FIFO
            current_node = current_path[-1][0]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return self.__result(current_path, visited, lst)
            self.__expand(current_path, lst)
        return None, 0, visited, []

    def __expand(self, current_path, lst):
        adjacent_nodes = self.__graph[current_path[-1][0]]
        adjacent_nodes.sort()                     # sorted, to get the same answer as the labs
        for node, cost in adjacent_nodes:
            new_path = current_path.copy()
            new_path.append((node, cost))
            lst.append(new_path)

    def __result(self, path, explored, lst):
        nodes = list(map(lambda x: x[0], path))
        cost = sum(map(lambda x: x[1], path))
        frontier = list(map(lambda p: p[-1][0], lst))
        return nodes, cost, explored, frontier

    #________________________________________________________________________________________________________
    # Depth-limited search: DFS that does not go deeper than limit. It returns "cutoff" when the
    # limit stopped it. visited is a dict {node: depth}: a node is expanded again only when it is
    # reached at a smaller depth, otherwise a deep first visit could hide a shallow goal.
    def DLS(self, goal, start, limit):
        lst = [[(start, 0)]]
        visited = {}
        expanded = []
        cutoff = False
        while lst:
            current_path = lst.pop()              # LIFO, like DFS
            current_node = current_path[-1][0]
            depth = len(current_path) - 1
            if current_node in visited.keys() and visited[current_node] <= depth:
                continue
            visited[current_node] = depth
            expanded.append(current_node)
            if current_node == goal:
                return self.__result(current_path, expanded, lst)
            if depth == limit:
                cutoff = True
            else:
                self.__expand(current_path, lst)
        if cutoff:
            return "cutoff", 0, expanded, []
        return None, 0, expanded, []

    # Iterative deepening: DLS with limit 0, 1, 2, ... until the answer is not "cutoff"
    def IDS(self, goal, start, max_limit=200):
        expanded = []
        for limit in range(max_limit + 1):
            path, cost, expanded_now, frontier = self.DLS(goal, start, limit)
            expanded = expanded + expanded_now
            if path != "cutoff":
                return path, cost, expanded, frontier
        return None, 0, expanded, []
