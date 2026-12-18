# heist.py - HEIST: Outsmart the Algorithm
# AI301 Artificial Intelligence, course project. Run it with:   python heist.py
#
# Every line uses only what the AI sections (labs) teach:
#   Lab 2: print/input, lists, tuples, dicts, loops, functions, classes and inheritance
#   Lab 3 and Lab 4: the Graph class with DFS, BFS and UCS      -> graph.py
# The guards are in guards.py, the museum maps in levels.py and the bonus level in vault.py.

from graph import *
from guards import *
from levels import *
from vault import *

MOVES = {"w": (-1, 0), "a": (0, -1), "s": (1, 0), "d": (0, 1)}   # up, left, down, right
COST = {".": 1, "g": 5, "E": 1, "V": 1, "D": 1}   # turns needed to step onto a tile
BLOCKED = ["#", "X"]                              # walls and locked doors
SIGHT = 4            # a guard sees 4 tiles straight ahead
HEARING = 15         # a guard hears a coin up to 15 tiles away (Manhattan distance)
COIN_RANGE = 6       # a coin flies up to 6 tiles
SCENT_BONUS = 12     # fake scent adds 12 to h(n) on its tiles
SCENT_TURNS = 20
XRAY_TURNS = 3
GADGET_NAMES = {"c": "coin", "g": "glass", "f": "scent", "l": "lock", "x": "x-ray"}


def ask(question):
    # the first word the player types, in lower case ("" if they only press Enter)
    words = input(question).lower().split()
    if words == []:
        return ""
    return words[0]


def stars_text(stars):
    return "*" * stars + "-" * (3 - stars)


class Game:
    def __init__(self, number):
        self.number = number
        self.level = LEVELS[number - 1]
        self.map = [list(row) for row in self.level["map"]]     # a matrix of characters
        self.rows = len(self.map)
        self.cols = len(self.map[0])
        for r in range(self.rows):
            if "E" in self.map[r]:
                self.exit = (r, self.map[r].index("E"))
        self.thief = self.exit
        self.has_diamond = False
        self.seen = False
        self.turn = 0
        self.points = 0
        self.gadgets = self.level["gadgets"].copy()
        self.guards = []
        for letter, points, limit in self.level["guards"]:
            self.guards.append(make_guard(letter, points[0], route_tiles(points), limit))
        self.coins = []          # tiles with a coin on them
        self.scent = []          # tiles with fake scent on them
        self.scent_left = 0
        self.xray_left = 0
        self.messages = []

    #________________________________________________________________________________________________________
    # the museum
    def tile(self, pos):
        return self.map[pos[0]][pos[1]]

    def is_blocked(self, pos):
        r, c = pos
        if r < 0 or r >= self.rows or c < 0 or c >= self.cols:
            return True
        return self.map[r][c] in BLOCKED

    def build_graph(self, goal):
        # The museum as a weighted, directed graph (Lab 3): every free tile is a vertex (row, col),
        # and the edge into a tile has the cost of stepping onto it: 1 for floor, 5 for broken glass.
        # h(n) is the Manhattan distance to the goal (Lecture 4), plus the fake scent.
        graph = Graph()
        heuristic = {}
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.is_blocked((r, c)):
                    graph.add_vertex((r, c))
                    heuristic[(r, c)] = abs(r - goal[0]) + abs(c - goal[1])
                    if (r, c) in self.scent:
                        heuristic[(r, c)] += SCENT_BONUS
                    for dr, dc in DIRECTIONS:
                        if not self.is_blocked((r + dr, c + dc)):
                            graph.add_edge((r, c), (r + dr, c + dc), COST[self.map[r + dr][c + dc]])
        graph.set_heuristic(heuristic)
        return graph

    def say(self, text):
        self.messages.append(text)

    #________________________________________________________________________________________________________
    # what the guards see
    def sight_tiles(self, guard):
        tiles = [guard.pos]
        r, c = guard.pos
        dr, dc = guard.facing
        for i in range(SIGHT):
            r, c = r + dr, c + dc
            if self.is_blocked((r, c)):
                break
            tiles.append((r, c))
        return tiles

    def look(self):
        for guard in self.guards:
            if self.thief in self.sight_tiles(guard):
                if not self.seen:
                    self.say("You have been SEEN! (no star for staying hidden)")
                self.seen = True
                chasing = guard.reason == "you" and guard.state in ["think", "walk"]
                if not chasing and guard.alert(self, self.thief, "you"):
                    self.say(f"{guard.label()} sees you and plans a route to you.")

    def caught(self):
        for guard in self.guards:
            if guard.pos == self.thief:
                self.say(f"{guard.label()} CAUGHT you!")
                return True
        return False

    #________________________________________________________________________________________________________
    # drawing the screen
    def symbol(self, pos, marks, sight):
        if pos == self.thief:
            return "@"
        for guard in self.guards:
            if guard.pos == pos:
                return guard.letter
        if pos in self.coins:
            return "o"
        if self.tile(pos) != ".":
            return self.tile(pos)          # wall, door, glass, vault or exit
        if pos in marks.keys():
            return marks[pos]
        if pos in sight:
            return "-"
        if pos in self.scent:
            return "~"
        return "."

    def xray_marks(self):
        # explored tiles, then the frontier, then the planned path, of every guard that has a plan
        planning = [guard for guard in self.guards if guard.state in ["think", "walk"]]
        marks = {}
        for guard in planning:
            for t in guard.explored:
                marks[t] = ":"
        for guard in planning:
            for t in guard.frontier:
                if t not in guard.explored:
                    marks[t] = "*"
        for guard in planning:
            for t in guard.path:
                marks[t] = "+"
        return marks

    def draw(self):
        print()
        print("=" * 64)
        print(f" Level {self.number}: {self.level['name']}      Turn {self.turn}   (target: {self.level['target']})")
        diamond = "yes" if self.has_diamond else "no"
        seen = "yes" if self.seen else "no"
        print(f" Diamond: {diamond}    Seen: {seen}    Bonus points: {self.points}")
        print()
        marks = {}
        if self.xray_left > 0:
            marks = self.xray_marks()
        sight = []
        for guard in self.guards:
            sight += self.sight_tiles(guard)
        for r in range(self.rows):
            line = ""
            for c in range(self.cols):
                line += " " + self.symbol((r, c), marks, sight)
            print(line)
        print()
        for guard in self.guards:
            print("  " + guard.status())
        text = "  Gadgets: "
        for key in GADGET_NAMES.keys():
            if key in self.gadgets.keys():
                text += f"{key} {GADGET_NAMES[key]} x{self.gadgets[key]}    "
        print(text)
        if self.xray_left > 0:
            print(f"  X-ray on ({count(self.xray_left, 'turn')} left):   : explored   * frontier   + planned path")
            for guard in self.guards:
                if guard.state in ["think", "walk"]:
                    print(f"     {guard.label()}: expanded {len(guard.explored)} tiles, path cost {guard.cost}")
        for text in self.messages:
            print("  > " + text)
        self.messages = []

    #________________________________________________________________________________________________________
    # the thief's commands. Each returns how many turns it takes (0 = free).
    def thief_action(self, cmd):
        if cmd == "":
            return 1                                # Enter: wait one turn
        if cmd in MOVES.keys():
            return self.move_thief(cmd)
        if cmd == "h":
            show_help()
            return 0
        key = cmd[0]
        if key not in GADGET_NAMES.keys():
            self.say("Unknown command. Type h for help.")
            return 0
        if key not in self.gadgets.keys() or self.gadgets[key] == 0:
            self.say(f"You have no {GADGET_NAMES[key]} left.")
            return 0
        if key == "g":
            return self.drop_glass()
        if key == "f":
            return self.drop_scent()
        if key == "x":
            return self.use_xray()
        direction = cmd[1:]                         # a coin and a lock need a direction: cd, ls
        if direction not in MOVES.keys():
            self.say(f"Add a direction (w, a, s or d), e.g. {key}d.")
            return 0
        if key == "c":
            return self.throw_coin(direction)
        return self.lock_door(direction)

    def move_thief(self, key):
        target = (self.thief[0] + MOVES[key][0], self.thief[1] + MOVES[key][1])
        if self.is_blocked(target):
            self.say("A wall is in the way.")
            return 0
        self.thief = target
        if self.tile(target) == "V":
            self.has_diamond = True
            self.map[target[0]][target[1]] = "."
            self.say("You took the DIAMOND! Now get back to the exit E.")
        if self.tile(target) == "g":
            self.say("Broken glass: crossing it takes 5 turns.")
            return 5
        return 1

    def throw_coin(self, key):
        dr, dc = MOVES[key]
        r, c = self.thief
        for i in range(COIN_RANGE):
            if self.is_blocked((r + dr, c + dc)):
                break
            r, c = r + dr, c + dc
        if (r, c) == self.thief:
            self.say("A wall is right there.")
            return 0
        self.gadgets["c"] -= 1
        self.coins.append((r, c))
        heard = []
        letters = ""
        for guard in self.guards:
            if abs(guard.pos[0] - r) + abs(guard.pos[1] - c) <= HEARING and guard.alert(self, (r, c), "coin"):
                heard.append(guard)
                letters += " " + guard.letter
        if heard == []:
            self.say("Clink! No guard heard the coin.")
            return 1
        self.say("Clink! The coin was heard by:" + letters)
        if self.xray_left > 0 and len(heard) > 1:
            self.predict(heard, letters)
        return 1

    def predict(self, heard, letters):
        # X-ray bonus: guess which guard reaches the coin first (thinking turns + glass + path cost)
        arrive = {}
        for guard in heard:
            arrive[guard.letter] = guard.think_left + guard.glass_left + guard.cost
        first = min([arrive[letter] for letter in arrive.keys()])
        answer = ask(f"  X-ray bonus! Which guard reaches the coin first?{letters}: ").upper()
        if answer in arrive.keys() and arrive[answer] == first:
            self.points += 1
            print("  Correct! +1 bonus point.")
        else:
            print("  Not this time.")
        for guard in heard:
            print(f"     {guard.label()}: expanded {len(guard.explored)}, thinks {guard.think_left}, "
                  f"path cost {guard.cost}, arrives in {count(arrive[guard.letter], 'turn')}")
        input("  Press Enter to go on...")

    def drop_glass(self):
        r, c = self.thief
        if self.map[r][c] != ".":
            self.say("You can only scatter glass on plain floor.")
            return 0
        self.map[r][c] = "g"
        self.gadgets["g"] -= 1
        self.say("You scattered broken glass. Stepping on it costs 5 turns.")
        return 1

    def drop_scent(self):
        # fake scent on every free tile up to 2 steps from you
        tr, tc = self.thief
        self.scent = []
        for r in range(tr - 2, tr + 3):
            for c in range(tc - 2, tc + 3):
                if abs(r - tr) + abs(c - tc) <= 2 and not self.is_blocked((r, c)):
                    self.scent.append((r, c))
        self.scent_left = SCENT_TURNS
        self.gadgets["f"] -= 1
        self.say(f"Fake scent: for {SCENT_TURNS} turns the Hound and the Inspector think these tiles are far away.")
        return 1

    def lock_door(self, key):
        door = (self.thief[0] + MOVES[key][0], self.thief[1] + MOVES[key][1])
        if self.tile(door) != "D":
            self.say("There is no open door there.")
            return 0
        if door in [guard.pos for guard in self.guards]:
            self.say("A guard is standing in the doorway.")
            return 0
        self.map[door[0]][door[1]] = "X"
        self.gadgets["l"] -= 1
        self.say("Door locked: the graph lost a link, so guards must plan new routes.")
        return 1

    def use_xray(self):
        self.xray_left = XRAY_TURNS
        self.gadgets["x"] -= 1
        self.say("X-ray goggles on: you see every guard's search.")
        return 0

    #________________________________________________________________________________________________________
    # the turns
    def guards_turn(self):
        # every guard acts once. Returns True if the thief is caught.
        for guard in self.guards:
            guard.act(self)
        self.turn += 1
        if self.xray_left > 0:
            self.xray_left -= 1
        if self.scent_left > 0:
            self.scent_left -= 1
            if self.scent_left == 0:
                self.scent = []
                self.say("The fake scent has faded.")
        if self.caught():
            return True
        self.look()
        return False

    def play(self):
        # returns "win", "caught", "quit" or "restart"
        print()
        for line in self.level["intro"]:
            print("  " + line)
        input("  Press Enter to start...")
        while not (self.thief == self.exit and self.has_diamond):
            self.draw()
            cmd = ask("  Your move (h = help): ")
            if cmd == "q":
                return "quit"
            if cmd == "r":
                return "restart"
            turns = self.thief_action(cmd)
            if self.caught():
                return "caught"
            if turns > 0:
                self.look()
            for i in range(turns):
                if self.guards_turn():
                    return "caught"
        return "win"

    def report(self, result):
        # the last screen of a level; returns the stars earned
        self.draw()
        print()
        stars = 0
        if result == "win":
            stars = 1
            print("  You escaped with the diamond!              *  escaped")
            if self.seen:
                print("  A guard saw you.                           -  hidden")
            else:
                stars += 1
                print("  No guard ever saw you.                     *  hidden")
            text = f"  {self.turn} turns, target {self.level['target']}."
            text += " " * (45 - len(text))
            if self.turn <= self.level["target"]:
                stars += 1
                print(text + "*  fast")
            else:
                print(text + "-  fast")
        else:
            print("  CAUGHT. Study how the guard searched, then try again.")
        print(f"  Stars: {stars_text(stars)}    Bonus points: {self.points}")
        print()
        print("  How the guards searched in this level:")
        for guard in self.guards:
            print(f"     {guard.label()}: searched {count(guard.searches, 'time')}, "
                  f"{count(guard.total_expanded, 'tile')} expanded, {count(guard.total_think, 'turn')} thinking")
        return stars


#____________________________________________________________________________________________________________
def show_help():
    lines = [
        "",
        "HOW TO PLAY",
        "You are a thief in a museum at night. Reach the vault V, take the diamond,",
        "and walk back to the exit E. Type a command and press Enter; then every guard",
        "takes one turn.",
        "",
        "  w a s d      move up / left / down / right      Enter  wait one turn",
        "  c + w/a/s/d  throw a noise coin (it flies up to 6 tiles), e.g.  cd",
        "  g            scatter broken glass on your tile",
        "  f            drop fake scent on the tiles around you",
        "  l + w/a/s/d  lock the door next to you, e.g.  ls",
        "  x            put on X-ray goggles (free, 3 turns)",
        "  r  restart the level    q  quit to the menu    h  this help",
        "",
        "MAP   @ you   E exit   V vault   # wall   . floor   D door   X locked door",
        "      g broken glass (5 turns to cross, for everyone)   o coin   ~ fake scent",
        "      - what a guard sees (4 tiles straight ahead; walls block it)",
        "      X-ray:  : explored   * frontier   + planned path",
        "",
        f"GUARDS  A guard hears a coin up to {HEARING} tiles away. When it hears a coin or sees",
        "you, that tile becomes its goal. It runs its search algorithm, stands still",
        "1 turn for every 20 tiles it expanded, then walks the path it found.",
        "",
        "  F Floodlight      BFS        fewest steps, ignores glass, big search",
        "  T Tunneler        DFS        long wandering paths, small search",
        "  A Accountant      UCS        cheapest path, avoids glass, biggest search",
        "  H Hound           Greedy     rushes at what looks closest, not optimal",
        "  I Inspector       A*         cheapest path, small search; fake scent fools it",
        "  L Leashed Dog     DLS        cannot go more than its leash from its post",
        "  N Night Watchman  IDS        repeats its search deeper and deeper: slow to start",
        "",
        "STARS  1 for escaping with the diamond, 1 if no guard ever saw you,",
        "       1 if you finish within the turn target.",
        "",
    ]
    for line in lines:
        print("  " + line)
    input("  Press Enter to go back...")


def main():
    best = [0] * len(LEVELS)        # the best stars of every level
    vault_open = False
    bonus = 0
    print()
    print("  ##################################################")
    print("  #    HEIST: Outsmart the Algorithm               #")
    print("  #    every guard is a search algorithm (AI301)   #")
    print("  ##################################################")
    numbers = [str(i + 1) for i in range(len(LEVELS))]
    while True:
        print()
        for i in range(len(LEVELS)):
            name = LEVELS[i]["name"]
            print(f"   {i + 1}  {name + ' ' * (16 - len(name))} [{stars_text(best[i])}]   {LEVELS[i]['teaches']}")
        vault_text = "opened" if vault_open else "locked"
        print(f"   {len(LEVELS) + 1}  Vault Lock       [{vault_text}]   bonus: minimax with alpha-beta")
        print(f"   Stars: {sum(best)} of {3 * len(LEVELS)}    Bonus points: {bonus}")
        print("   h  how to play      q  quit")
        choice = ask("  Choose a level: ")
        if choice == "q":
            print("  Bye!")
            break
        if choice == "h":
            show_help()
        elif choice == str(len(LEVELS) + 1):
            if play_vault():
                vault_open = True
        elif choice in numbers:
            number = int(choice)
            result = "restart"
            while result == "restart":
                game = Game(number)
                result = game.play()
                if result == "win" or result == "caught":
                    bonus += game.points
                    best[number - 1] = max(best[number - 1], game.report(result))
                    if ask("  r = play again, Enter = menu: ") == "r":
                        result = "restart"


main()
