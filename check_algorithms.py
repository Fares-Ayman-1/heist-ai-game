# check_algorithms.py - checks the guards' search algorithms on the labs' example graph
#
# The graph is the one from Lab 3 and Lab 4 (S is the start, G is the goal).
# Run:  python check_algorithms.py
# Every line prints PASS or FAIL, and the last line gives the total.

from graph import *

results = []


def check(name, got, expected):
    if got == expected:
        results.append(True)
        print("PASS ", name, "->", got)
    else:
        results.append(False)
        print("FAIL ", name, "-> got", got, "but expected", expected)


# The lab graph (Lab 3 and Lab 4 notebooks)
my_graph = Graph("S", directed=True, weighted=True)
my_graph.add_vertex("A")
my_graph.add_vertex("B")
my_graph.add_vertex("C")
my_graph.add_vertex("D")
my_graph.add_vertex("G")
my_graph.add_vertex("Z")          # not in the lab: a node nothing leads to, to test failure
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
path, visited, frontier = my_graph.DFS("G", start="S")
check("DFS path", path, ["S", "D", "G"])
path, visited, frontier = my_graph.BFS("G", start="S")
check("BFS path", path, ["S", "D", "G"])

# Lab 4: UCS finds the cheapest path
ucs_path, ucs_cost, ucs_visited, frontier = my_graph.UCS("G", start="S")
check("UCS path", ucs_path, ["S", "A", "C", "G"])
check("UCS cost", ucs_cost, 8)

# Lecture 4: Greedy best-first follows h only, so it is fast but not optimal here
path, cost, visited, frontier = my_graph.GREEDY("G", start="S")
check("Greedy path", path, ["S", "D", "G"])
check("Greedy cost (not the cheapest)", cost, 10)

# Lecture 4: A* with an admissible h finds the same cheapest path as UCS
path, cost, astar_visited, frontier = my_graph.A_STAR("G", start="S")
check("A* path", path, ["S", "A", "C", "G"])
check("A* cost", cost, 8)
check("A* expands no more nodes than UCS", len(astar_visited) <= len(ucs_visited), True)

# Lecture 3: depth-limited search and iterative deepening
path, expanded, frontier = my_graph.DLS("G", start="S", limit=1)
check("DLS limit 1 (G is 2 steps away)", path, "cutoff")
path, expanded, frontier = my_graph.DLS("G", start="S", limit=2)
check("DLS limit 2 reaches G", path != None and path != "cutoff" and path[-1] == "G", True)
path, expanded, frontier = my_graph.IDS("G", start="S")
check("IDS path (the shallowest goal)", path, ["S", "D", "G"])

# A goal that cannot be reached: every search returns None instead of raising
path, visited, frontier = my_graph.BFS("Z", start="S")
check("BFS to an unreachable node", path, None)
path, cost, visited, frontier = my_graph.A_STAR("Z", start="S")
check("A* to an unreachable node", path, None)
path, expanded, frontier = my_graph.IDS("Z", start="S", max_limit=10)
check("IDS to an unreachable node", path, None)

passed = 0
for result in results:
    if result:
        passed += 1
print()
print("Passed", passed, "of", len(results), "checks")
