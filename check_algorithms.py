# check_algorithms.py - checks the guards' search algorithms on the labs' example graph
#
# The graph is the one from Lab 3 and Lab 4 (S is the start, G is the goal).
# Run:  python check_algorithms.py
# Every line prints PASS or FAIL, and the last line gives the total.

from graph import *

results = []


def check(name, got, expected):
    results.append(got == expected)
    if got == expected:
        print("PASS ", name, "->", got)
    else:
        print("FAIL ", name, "-> got", got, "but expected", expected)


# The lab graph (Lab 3 and Lab 4 notebooks), plus Z: a node nothing leads to, to test failure
my_graph = Graph()
for vertex in ["S", "A", "B", "C", "D", "G", "Z"]:
    my_graph.add_vertex(vertex)
my_graph.add_edge("S", "B", 3)
my_graph.add_edge("S", "A", 2)
my_graph.add_edge("S", "D", 5)
my_graph.add_edge("A", "C", 4)
my_graph.add_edge("C", "G", 2)
my_graph.add_edge("C", "D", 1)
my_graph.add_edge("B", "D", 4)
my_graph.add_edge("D", "G", 5)

# h(n) for Greedy and A*: never more than the real cheapest cost to G, so it is admissible
# (real costs: S 8, A 6, B 9, C 2, D 5, G 0)
my_graph.set_heuristic({"S": 6, "A": 5, "B": 8, "C": 2, "D": 4, "G": 0, "Z": 0})

print("Lab graph:", my_graph.get_graph())
print()

# Lab 3: DFS and BFS
path, cost, visited, frontier = my_graph.DFS("G", "S")
check("DFS path", path, ["S", "D", "G"])
path, cost, visited, frontier = my_graph.BFS("G", "S")
check("BFS path", path, ["S", "D", "G"])

# Lab 4: UCS finds the cheapest path
path, cost, ucs_visited, frontier = my_graph.UCS("G", "S")
check("UCS path", path, ["S", "A", "C", "G"])
check("UCS cost", cost, 8)

# Lecture 4: Greedy best-first follows h only, so it is fast but not optimal here
path, cost, visited, frontier = my_graph.GREEDY("G", "S")
check("Greedy path", path, ["S", "D", "G"])
check("Greedy cost (not the cheapest)", cost, 10)

# Lecture 4: A* with an admissible h finds the same cheapest path as UCS
path, cost, astar_visited, frontier = my_graph.A_STAR("G", "S")
check("A* path", path, ["S", "A", "C", "G"])
check("A* cost", cost, 8)
check("A* expands no more nodes than UCS", len(astar_visited) <= len(ucs_visited), True)

# Lecture 3: depth-limited search and iterative deepening
path, cost, expanded, frontier = my_graph.DLS("G", "S", 1)
check("DLS limit 1 (G is 2 steps away)", path, "cutoff")
path, cost, expanded, frontier = my_graph.DLS("G", "S", 2)
check("DLS limit 2 reaches G", path, ["S", "D", "G"])
path, cost, expanded, frontier = my_graph.IDS("G", "S")
check("IDS path (the shallowest goal)", path, ["S", "D", "G"])

# A goal that cannot be reached: every search returns None instead of raising
path, cost, visited, frontier = my_graph.BFS("Z", "S")
check("BFS to an unreachable node", path, None)
path, cost, visited, frontier = my_graph.A_STAR("Z", "S")
check("A* to an unreachable node", path, None)
path, cost, expanded, frontier = my_graph.IDS("Z", "S", 10)
check("IDS to an unreachable node", path, None)

print()
print("Passed", len([r for r in results if r]), "of", len(results), "checks")
