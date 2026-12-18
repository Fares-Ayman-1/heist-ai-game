# graph.py - the Graph class from the AI301 sections (labs)
#
#   Lab 3: __init__, add_vertex, add_edge, get_graph, DFS, BFS
#   Lab 4: UCS and __path_cost
#   Lab 4's UCS loop with another sort key (Lecture 4): GREEDY and A_STAR
#   Lab 3's DFS loop with a depth limit (Lecture 3): DLS and IDS
#
# What is different from the lab code, and why:
#   1. The print() messages are removed, because the game adds hundreds of tiles.
#   2. Every search also returns lst, the paths still waiting to be expanded
#      (the frontier), so the X-ray goggles can show it.
#   3. If the goal cannot be reached, a search returns None as the path instead of
#      raise Exception("Search Failed !"). The labs do not teach try/except, so the
#      game could not catch the exception and would stop.
#   4. set_heuristic() stores h(n) for GREEDY and A_STAR.


# Make a Graph class
class Graph:
    def __init__(self, root=None, weighted=None, directed=None):
        # Adjacency list representation
        if root:
            self.__graph = {root: []}
        else:
            self.__graph = {"root": []}
        self.__weighted = weighted
        if weighted == True:
            self.__weighted = weighted
        elif self.__weighted != None:
            raise Exception("weighted parameter should be True or None")
        self.__directed = False
        if directed == True:
            self.__directed = directed
        elif self.__directed == None:
            raise Exception("directed parameter should be True or None")
        self.__heuristic = {}
    #________________________________________________________________________________________________________
    def add_vertex(self, vertex):
        if vertex not in self.__graph.keys():
            self.__graph[vertex] = []
    #________________________________________________________________________________________________________
    def add_edge(self, vertex_1, vertex_2, weight=None):
        if vertex_1 in self.__graph.keys() and vertex_2 in self.__graph.keys():
            if not self.__directed:
                if not self.__weighted:
                    self.__graph[vertex_1].append(vertex_2)
                    self.__graph[vertex_2].append(vertex_1)
                else:
                    if weight != None:
                        self.__graph[vertex_1].append((vertex_2, weight))
                        self.__graph[vertex_2].append((vertex_1, weight))
                    else:
                        raise Exception("It should be a weight for the edge")
            else:
                if not self.__weighted:
                    self.__graph[vertex_1].append(vertex_2)
                else:
                    if weight != None:
                        self.__graph[vertex_1].append((vertex_2, weight))
                    else:
                        raise Exception("It should be a weight for the edge")
        else:
            raise Exception("It should be both vertices exist in the graph !")
    #________________________________________________________________________________________________________
    def get_graph(self):
        return self.__graph
    #________________________________________________________________________________________________________
    def set_heuristic(self, heuristic):
        # heuristic is a dict {node: h(node)}, used by GREEDY and A_STAR
        self.__heuristic = heuristic
    #________________________________________________________________________________________________________
    def DFS(self, goal, start=None):
        if start != None:
            lst = [[start]]
        else:
            lst = [["root"]]
        visited = []
        while lst:
            # basic search
            current_path = lst.pop()  # LIFO
            current_node = current_path[-1]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return current_path, visited, lst
            else:
                # Sort all elements alphabetically to get a unified answer !
                # Sorting in ascending order to follow "LIFO" principle !
                adjacent_nodes = self.__graph[current_node]
                adjacent_nodes.sort()
                if self.__weighted:
                    for node, _ in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
                else:
                    for node in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
        return None, visited, lst      # the lab code: raise Exception("Search Failed !")
    #________________________________________________________________________________________________________
    def BFS(self, goal, start=None):
        if start != None:
            lst = [[start]]
        else:
            lst = [["root"]]
        visited = []
        while lst:
            # basic search
            current_path = lst.pop(0)  # FIFO
            current_node = current_path[-1]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return current_path, visited, lst
            else:
                # Sort all elements alphabetically to get a unified answer !
                # Sorting in ascending order to follow "FIFO" principle !
                adjacent_nodes = self.__graph[current_node]
                adjacent_nodes.sort()
                if self.__weighted:
                    for node, _ in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
                else:
                    for node in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
        return None, visited, lst      # the lab code: raise Exception("Search Failed !")
    #________________________________________________________________________________________________________
    def UCS(self, goal, start=None):
        if not self.__weighted:
            raise Exception("Uniform cost Search only works with Weighted Graphs !")
        if start != None:
            lst = [[(start, 0)]]
        else:
            lst = [[("root", 0)]]
        visited = []
        while lst:
            # Sort all elements alphabetically to get a unified answer !
            # Sorting based on total path cost and alphabetical order to follow "FIFO + Priority" principle
            lst.sort(key=self.__path_cost)
            # basic search
            current_path = lst.pop(0)  # FIFO
            current_node = current_path[-1][0]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return list(map(lambda x: x[0], current_path)), sum(map(lambda x: x[-1], current_path)), visited, lst
            else:
                adjacent_nodes = self.__graph[current_node]
                for node, cost in adjacent_nodes:
                    new_path = current_path.copy()
                    new_path.append((node, cost))
                    lst.append(new_path)
        return None, 0, visited, lst   # the lab code: raise Exception("Search Failed !")

    def __path_cost(self, path):
        total_cost = 0
        for node, cost in path:
            total_cost += cost
        return total_cost, path[-1][0]
    #________________________________________________________________________________________________________
    # GREEDY best-first search (Lecture 4) = Lab 4's UCS loop, sorted by h(n) instead of g(n)
    def GREEDY(self, goal, start=None):
        if start != None:
            lst = [[(start, 0)]]
        else:
            lst = [[("root", 0)]]
        visited = []
        while lst:
            lst.sort(key=self.__h_cost)        # the only line that differs from UCS
            current_path = lst.pop(0)
            current_node = current_path[-1][0]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return list(map(lambda x: x[0], current_path)), sum(map(lambda x: x[-1], current_path)), visited, lst
            else:
                adjacent_nodes = self.__graph[current_node]
                for node, cost in adjacent_nodes:
                    new_path = current_path.copy()
                    new_path.append((node, cost))
                    lst.append(new_path)
        return None, 0, visited, lst

    def __h_cost(self, path):
        # h(n) of the last node of the path, then the node name (to break ties like the labs)
        return self.__heuristic[path[-1][0]], path[-1][0]
    #________________________________________________________________________________________________________
    # A* search (Lecture 4) = Lab 4's UCS loop, sorted by f(n) = g(n) + h(n)
    def A_STAR(self, goal, start=None):
        if start != None:
            lst = [[(start, 0)]]
        else:
            lst = [[("root", 0)]]
        visited = []
        while lst:
            lst.sort(key=self.__f_cost)        # the only line that differs from UCS
            current_path = lst.pop(0)
            current_node = current_path[-1][0]
            if current_node in visited:
                continue
            visited.append(current_node)
            if current_node == goal:
                return list(map(lambda x: x[0], current_path)), sum(map(lambda x: x[-1], current_path)), visited, lst
            else:
                adjacent_nodes = self.__graph[current_node]
                for node, cost in adjacent_nodes:
                    new_path = current_path.copy()
                    new_path.append((node, cost))
                    lst.append(new_path)
        return None, 0, visited, lst

    def __f_cost(self, path):
        # g(n) is Lab 4's path cost; f(n) = g(n) + h(n)
        total_cost = 0
        for node, cost in path:
            total_cost += cost
        return total_cost + self.__heuristic[path[-1][0]], path[-1][0]
    #________________________________________________________________________________________________________
    # Depth-limited search (Lecture 3) = Lab 3's DFS loop that stops at depth = limit.
    # It returns "cutoff" when the limit stopped it, and None when there is no path at all.
    # visited is a dict {node: depth}: a node is expanded again only when it is reached
    # by a shorter path, otherwise a deep first visit would hide a shallow solution.
    def DLS(self, goal, start=None, limit=0):
        if start != None:
            lst = [[start]]
        else:
            lst = [["root"]]
        visited = {}
        expanded = []          # every expansion in order (a node can appear twice)
        cutoff = False
        while lst:
            current_path = lst.pop()  # LIFO
            current_node = current_path[-1]
            depth = len(current_path) - 1
            if current_node in visited.keys() and visited[current_node] <= depth:
                continue
            visited[current_node] = depth
            expanded.append(current_node)
            if current_node == goal:
                return current_path, expanded, lst
            elif depth == limit:
                cutoff = True              # deeper nodes exist, but the limit stops here
            else:
                adjacent_nodes = self.__graph[current_node]
                adjacent_nodes.sort()
                if self.__weighted:
                    for node, _ in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
                else:
                    for node in adjacent_nodes:
                        new_path = current_path.copy()
                        new_path.append(node)
                        lst.append(new_path)
        if cutoff:
            return "cutoff", expanded, lst
        return None, expanded, lst
    #________________________________________________________________________________________________________
    # Iterative deepening search (Lecture 3): DLS with limit 0, 1, 2, ... until the result is not "cutoff"
    def IDS(self, goal, start=None, max_limit=200):
        expanded = []
        for limit in range(max_limit + 1):
            path, expanded_now, lst = self.DLS(goal, start, limit)
            expanded = expanded + expanded_now
            if path != "cutoff":
                return path, expanded, lst
        return None, expanded, lst
