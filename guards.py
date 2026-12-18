# guards.py - the museum guards
#
# Every guard is an agent (Lecture 1):
#   - while patrolling it is a simple reflex agent: it follows a fixed route;
#   - after a noise or after seeing you it is a goal-based agent: the tile becomes its goal,
#     it runs its search algorithm (Lectures 3-4) and walks the path it found.
#
# Guard is the parent class. Each guard type is a child class that overrides search():
# inheritance, super() and polymorphism, like Vehicle, Car, Boat and Plane in Lab 2.

THINK = 20      # after planning, a guard stands still 1 turn for every 20 tiles its search expanded

# the direction a guard faces: up, right, down, left (used to turn a guard that stands still)
TURNS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

def count(n, one, many):
    # "1 turn" or "3 turns"
    if n == 1:
        return f"{n} {one}"
    return f"{n} {many}"



class Guard:
    def __init__(self, letter, name, algorithm, start, route):
        self.letter = letter          # the letter shown on the map
        self.name = name
        self.algorithm = algorithm
        self.pos = start
        self.route = route            # patrol route: a list of tiles walked in a loop
        self.route_index = 0
        self.facing = (0, 1)
        if len(route) > 1:
            self.facing = (route[1][0] - route[0][0], route[1][1] - route[0][1])
        self.state = "patrol"         # "patrol", "think", "walk" or "stuck"
        self.reason = ""              # where it is going: "coin", "you" or "post"
        self.goal = None
        self.path = []                # tiles still to walk
        self.cost = 0                 # path cost of the last plan
        self.think_left = 0
        self.glass_left = 0           # turns still needed to cross broken glass
        self.explored = []            # the last search, shown by the X-ray goggles
        self.frontier = []
        self.searches = 0             # totals for the report at the end of the level
        self.total_expanded = 0
        self.total_think = 0

    def label(self):
        return f"{self.letter} {self.name} ({self.algorithm})"

    def search(self, graph, goal):
        # every guard type overrides this with its own algorithm
        # it returns: path (or None), explored tiles, frontier tiles
        return None, [], []

    def heard(self, game, goal):
        # True if the guard reacts to a coin at goal (the Leashed Dog changes this)
        return True

    #________________________________________________________________________________________________________
    def plan(self, game, goal, reason):
        # run the search; if it finds a path, start thinking, then walk it
        graph = game.build_graph(goal)
        path, explored, frontier = self.search(graph, goal)
        self.searches += 1
        self.total_expanded += len(explored)
        self.explored = explored
        self.frontier = frontier
        if path == None or path == "cutoff":
            return False
        self.goal = goal
        self.reason = reason
        self.path = path[1:]                        # path[0] is the tile it stands on
        self.cost = game.path_cost(self.path)
        self.think_left = len(explored) // THINK
        self.total_think += self.think_left
        if self.think_left > 0:
            self.state = "think"
        else:
            self.state = "walk"
        return True

    def alert(self, game, goal, reason):
        # a coin or the thief gives the guard a new goal. Returns True if it plans a route to it.
        if self.state != "patrol" and self.state != "stuck" and self.goal == goal:
            return False                            # it is already going there
        if reason == "coin" and not self.heard(game, goal):
            return False
        if self.plan(game, goal, reason):
            return True
        game.say(f"{self.label()} cannot find a way to its goal.")
        return False

    def go_back(self, game):
        # plan a route back to the patrol tile it left from
        post = self.route[self.route_index]
        if self.pos == post:
            self.state = "patrol"
            self.reason = ""
        elif not self.plan(game, post, "post"):
            self.state = "stuck"

    #________________________________________________________________________________________________________
    def act(self, game):
        # one turn of the guard
        if self.glass_left > 0:
            self.glass_left -= 1
        elif self.state == "think":
            self.think_left -= 1
            if self.think_left == 0:
                self.state = "walk"
        elif self.state == "walk":
            self.walk_step(game)
        elif self.state == "patrol":
            self.patrol_step(game)

    def walk_step(self, game):
        if len(self.path) == 0:
            self.arrive(game)
            return
        next_tile = self.path[0]
        if game.is_blocked(next_tile):              # you locked a door on its way
            game.say(f"{self.label()} finds a locked door and plans again.")
            if not self.plan(game, self.goal, self.reason):
                self.go_back(game)
            return
        self.path.pop(0)
        self.move(game, next_tile)
        if len(self.path) == 0:
            self.arrive(game)

    def arrive(self, game):
        if self.reason == "post":
            self.state = "patrol"
            self.reason = ""
            return
        if self.reason == "coin":
            game.pick_up_coin(self.pos)
            game.say(f"{self.label()} found only a coin and goes back to its post.")
        else:
            game.say(f"{self.label()} reached the place where it saw you.")
        self.go_back(game)

    def patrol_step(self, game):
        next_index = (self.route_index + 1) % len(self.route)
        next_tile = self.route[next_index]
        if next_tile == self.pos:                   # a guard on one tile turns around
            i = TURNS.index(self.facing)
            self.facing = TURNS[(i + 1) % 4]
            return
        if game.is_blocked(next_tile):              # a locked door blocks its route
            return
        self.route_index = next_index
        self.move(game, next_tile)

    def move(self, game, tile):
        self.facing = (tile[0] - self.pos[0], tile[1] - self.pos[1])
        self.pos = tile
        if game.tile(tile) == "g":
            self.glass_left = 4                     # broken glass costs 5 turns: this one + 4

    #________________________________________________________________________________________________________
    def status(self):
        text = self.label() + ": "
        if self.glass_left > 0:
            return text + "crossing broken glass"
        if self.state == "patrol":
            if len(self.route) == 1:
                return text + "on guard"
            return text + "patrolling"
        if self.state == "stuck":
            return text + "stuck (a locked door blocks its way back)"
        where = {"coin": "to the coin", "you": "after you!", "post": "back to its post"}[self.reason]
        if self.state == "think":
            return text + f"thinking ({count(self.think_left, 'more turn', 'more turns')}), then {where}"
        return text + f"walking {where} ({count(len(self.path), 'step', 'steps')} left)"


#____________________________________________________________________________________________________________
# One class per guard type. Only search() changes: the same idea as Lab 3, where DFS and BFS
# are the same loop and only the queue changes.

class Floodlight(Guard):
    def __init__(self, start, route):
        super().__init__("F", "Floodlight", "BFS", start, route)

    def search(self, graph, goal):
        path, visited, lst = graph.BFS(goal, start=self.pos)
        return path, visited, list(map(lambda p: p[-1], lst))


class Tunneler(Guard):
    def __init__(self, start, route):
        super().__init__("T", "Tunneler", "DFS", start, route)

    def search(self, graph, goal):
        path, visited, lst = graph.DFS(goal, start=self.pos)
        return path, visited, list(map(lambda p: p[-1], lst))


class Accountant(Guard):
    def __init__(self, start, route):
        super().__init__("A", "Accountant", "UCS", start, route)

    def search(self, graph, goal):
        path, cost, visited, lst = graph.UCS(goal, start=self.pos)
        return path, visited, list(map(lambda p: p[-1][0], lst))


class Hound(Guard):
    def __init__(self, start, route):
        super().__init__("H", "Hound", "Greedy", start, route)

    def search(self, graph, goal):
        path, cost, visited, lst = graph.GREEDY(goal, start=self.pos)
        return path, visited, list(map(lambda p: p[-1][0], lst))


class Inspector(Guard):
    def __init__(self, start, route):
        super().__init__("I", "Inspector", "A*", start, route)

    def search(self, graph, goal):
        path, cost, visited, lst = graph.A_STAR(goal, start=self.pos)
        return path, visited, list(map(lambda p: p[-1][0], lst))


class LeashedDog(Guard):
    def __init__(self, start, route, limit):
        super().__init__("L", "Leashed Dog", f"DLS, leash {limit}", start, route)
        self.limit = limit

    def search(self, graph, goal):
        # the dog only plans from its post, so the limit keeps it within `limit` steps of it
        path, expanded, lst = graph.DLS(goal, start=self.pos, limit=self.limit)
        return path, expanded, list(map(lambda p: p[-1], lst))

    def heard(self, game, goal):
        return self.pos == self.route[0]           # it only runs off when it is at its post

    def alert(self, game, goal, reason):
        if self.pos != self.route[0] and reason == "you":
            return False                            # away from its post it ignores you
        return super().alert(game, goal, reason)


class NightWatchman(Guard):
    def __init__(self, start, route):
        super().__init__("N", "Night Watchman", "IDS", start, route)

    def search(self, graph, goal):
        path, expanded, lst = graph.IDS(goal, start=self.pos)
        return path, expanded, list(map(lambda p: p[-1], lst))


def make_guard(letter, start, route, limit=0):
    # build the right child class from the letter used in levels.py
    if letter == "F":
        return Floodlight(start, route)
    if letter == "T":
        return Tunneler(start, route)
    if letter == "A":
        return Accountant(start, route)
    if letter == "H":
        return Hound(start, route)
    if letter == "I":
        return Inspector(start, route)
    if letter == "L":
        return LeashedDog(start, route, limit)
    if letter == "N":
        return NightWatchman(start, route)
    raise Exception("Unknown guard letter: " + letter)
