# guards.py - the museum guards
#
# Every guard is an agent (Lecture 1): while patrolling it is a simple reflex agent that
# follows a fixed route; after a noise or after seeing you it is a goal-based agent: the tile
# becomes its goal, it runs its search algorithm (Lectures 3-4) and walks the path it found.
#
# Guard is the parent class. Each guard type is a child class that only changes search():
# inheritance, super() and polymorphism, like Vehicle, Car, Boat and Plane in Lab 2.

THINK = 20      # after planning, a guard stands still 1 turn for every 20 tiles its search expanded
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]     # up, right, down, left (clockwise)


def count(n, word):
    # "1 turn" or "3 turns"
    if n == 1:
        return f"{n} {word}"
    return f"{n} {word}s"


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
        # every child class replaces this with its own algorithm
        return None, 0, [], []

    #________________________________________________________________________________________________________
    def plan(self, game, goal, reason):
        # run the search; if it finds a path, think for a while, then walk it
        path, cost, self.explored, self.frontier = self.search(game.build_graph(goal), goal)
        self.searches += 1
        self.total_expanded += len(self.explored)
        if path == None or path == "cutoff":
            return False
        self.goal, self.reason, self.cost = goal, reason, cost
        self.path = path[1:]                        # path[0] is the tile it stands on
        self.think_left = len(self.explored) // THINK
        self.total_think += self.think_left
        self.state = "think" if self.think_left > 0 else "walk"
        return True

    def alert(self, game, goal, reason):
        # a coin or the thief gives the guard a new goal. Returns True if it plans a route to it.
        if self.state != "patrol" and self.state != "stuck" and self.goal == goal:
            return False                            # it is already going there
        if self.plan(game, goal, reason):
            return True
        game.say(f"{self.label()} cannot find a way to its goal.")
        return False

    def go_back(self, game):
        # plan a route back to the patrol tile it left from
        post = self.route[self.route_index]
        if self.pos == post:
            self.state, self.reason = "patrol", ""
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
        if self.path != []:
            if game.is_blocked(self.path[0]):       # you locked a door on its way
                game.say(f"{self.label()} finds a locked door and plans again.")
                if not self.plan(game, self.goal, self.reason):
                    self.go_back(game)
                return
            self.move(game, self.path.pop(0))
        if self.path == []:
            self.arrive(game)

    def arrive(self, game):
        if self.reason == "post":
            self.state, self.reason = "patrol", ""
            return
        if self.reason == "coin":
            if self.pos in game.coins:
                game.coins.remove(self.pos)
            game.say(f"{self.label()} found only a coin and goes back to its post.")
        else:
            game.say(f"{self.label()} reached the place where it saw you.")
        self.go_back(game)

    def patrol_step(self, game):
        next_index = (self.route_index + 1) % len(self.route)
        next_tile = self.route[next_index]
        if next_tile == self.pos:                   # a guard on one tile turns around
            self.facing = DIRECTIONS[(DIRECTIONS.index(self.facing) + 1) % 4]
        elif not game.is_blocked(next_tile):        # a locked door stops its patrol
            self.route_index = next_index
            self.move(game, next_tile)

    def move(self, game, tile):
        self.facing = (tile[0] - self.pos[0], tile[1] - self.pos[1])
        self.pos = tile
        if game.tile(tile) == "g":
            self.glass_left = 4                     # broken glass costs 5 turns: this one + 4

    def status(self):
        text = self.label() + ": "
        if self.glass_left > 0:
            return text + "crossing broken glass"
        if self.state == "patrol":
            return text + ("on guard" if len(self.route) == 1 else "patrolling")
        if self.state == "stuck":
            return text + "stuck (a locked door blocks its way back)"
        where = {"coin": "to the coin", "you": "after you!", "post": "back to its post"}[self.reason]
        if self.state == "think":
            return text + f"thinking ({count(self.think_left, 'more turn')}), then {where}"
        return text + f"walking {where} ({count(len(self.path), 'step')} left)"


#____________________________________________________________________________________________________________
# One child class per guard type. Only search() changes: the same idea as Lab 3, where DFS and
# BFS are the same loop and only the way a path leaves the list changes.

class Floodlight(Guard):
    def __init__(self, start, route):
        super().__init__("F", "Floodlight", "BFS", start, route)

    def search(self, graph, goal):
        return graph.BFS(goal, self.pos)


class Tunneler(Guard):
    def __init__(self, start, route):
        super().__init__("T", "Tunneler", "DFS", start, route)

    def search(self, graph, goal):
        return graph.DFS(goal, self.pos)


class Accountant(Guard):
    def __init__(self, start, route):
        super().__init__("A", "Accountant", "UCS", start, route)

    def search(self, graph, goal):
        return graph.UCS(goal, self.pos)


class Hound(Guard):
    def __init__(self, start, route):
        super().__init__("H", "Hound", "Greedy", start, route)

    def search(self, graph, goal):
        return graph.GREEDY(goal, self.pos)


class Inspector(Guard):
    def __init__(self, start, route):
        super().__init__("I", "Inspector", "A*", start, route)

    def search(self, graph, goal):
        return graph.A_STAR(goal, self.pos)


class NightWatchman(Guard):
    def __init__(self, start, route):
        super().__init__("N", "Night Watchman", "IDS", start, route)

    def search(self, graph, goal):
        return graph.IDS(goal, self.pos)


class LeashedDog(Guard):
    def __init__(self, start, route, limit):
        super().__init__("L", "Leashed Dog", f"DLS, leash {limit}", start, route)
        self.limit = limit

    def search(self, graph, goal):
        # the dog only plans from its post, so the limit keeps it within `limit` steps of it
        return graph.DLS(goal, self.pos, self.limit)

    def alert(self, game, goal, reason):
        if self.pos != self.route[0]:
            return False                            # away from its post it ignores coins and you
        return super().alert(game, goal, reason)


def make_guard(letter, start, route, limit):
    # build the right child class from the letter used in levels.py
    if letter == "L":
        return LeashedDog(start, route, limit)
    kinds = {"F": Floodlight, "T": Tunneler, "A": Accountant, "H": Hound, "I": Inspector, "N": NightWatchman}
    return kinds[letter](start, route)
