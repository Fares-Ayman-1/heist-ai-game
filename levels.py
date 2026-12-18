# levels.py - the museum maps
#
# Map symbols:  #  wall    .  floor    g  broken glass (costs 5)    D  door
#               E  start and exit      V  the vault with the diamond
# A guard is (letter, patrol points, leash). The guard starts on the first point and walks
# straight from point to point in a loop. A single point means it stands still and turns around.


def route_tiles(points):
    # turn the patrol points into the list of tiles the guard walks, one step at a time
    tiles = []
    for i in range(len(points)):
        r, c = points[i]
        r2, c2 = points[(i + 1) % len(points)]
        while (r, c) != (r2, c2):
            tiles.append((r, c))
            if r < r2:
                r += 1
            elif r > r2:
                r -= 1
            elif c < c2:
                c += 1
            else:
                c -= 1
    if tiles == []:
        tiles = [points[0]]
    return tiles


LEVELS = [
    {
        "name": "Night Shift",
        "teaches": "BFS spreads in rings and finds the fewest steps",
        "target": 55,
        "gadgets": {"c": 3, "x": 1},
        "guards": [("F", [(3, 14), (3, 18), (3, 10)], 0)],
        "map": [
            "#####################",
            "#E.......#.........##",
            "#........#.........##",
            "#........D.........V#",
            "#........#.........##",
            "#........#.........##",
            "#####################",
        ],
        "intro": [
            "LEVEL 1: NIGHT SHIFT",
            "The Floodlight (F) walks up and down in front of the vault. It searches with",
            "BFS: when it hears a coin it finds the route with the fewest steps.",
            "Throw a coin (c + direction) to pull it away, then grab the diamond.",
        ],
    },
    {
        "name": "The Long Gallery",
        "teaches": "DFS is not optimal: its path can be very long",
        "target": 25,
        "gadgets": {"c": 2, "x": 1},
        "guards": [("T", [(7, 3)], 0)],
        "map": [
            "#######################",
            "#.....#...............#",
            "#.....#...............#",
            "#E....D...............#",
            "#.....#...............#",
            "#.....#...............#",
            "####.################.#",
            "#V....................#",
            "#######################",
        ],
        "intro": [
            "LEVEL 2: THE LONG GALLERY",
            "The Tunneler (T) stands in front of the vault. It searches with DFS: it dives",
            "down the first way it finds, so the route it walks can be very long.",
        ],
    },
    {
        "name": "Glass Hall",
        "teaches": "fewest steps is not the same as the cheapest path",
        "target": 45,
        "gadgets": {"c": 2, "g": 2, "x": 1},
        "guards": [("A", [(3, 16)], 0)],
        "map": [
            "###################",
            "#.................#",
            "#......ggg.......##",
            "#E.....ggg.......V#",
            "#......ggg.......##",
            "#.................#",
            "###################",
        ],
        "intro": [
            "LEVEL 3: GLASS HALL",
            "The Accountant (A) guards the vault. It searches with UCS: it always walks",
            "the cheapest route, so it goes around broken glass (cost 5), never across it.",
            "You can scatter glass too (g). UCS searches the most tiles, so it thinks longest.",
        ],
    },
    {
        "name": "Dead-End Wing",
        "teaches": "Greedy is fast but not optimal",
        "target": 50,
        "gadgets": {"c": 2, "x": 1},
        "guards": [("H", [(8, 15)], 0)],
        "map": [
            "#################",
            "#E..............#",
            "#.#############.#",
            "#.#...#...#...#.#",
            "#.#.#.#.#.#.#.#.#",
            "#.#.#.#.#.#.#.#.#",
            "#.#.#.#.#.#.#.#.#",
            "#.#.#.#.#.#.#.#.#",
            "#...#...#...#...#",
            "###############V#",
            "#################",
        ],
        "intro": [
            "LEVEL 4: DEAD-END WING",
            "The Hound (H) sits on the vault. It searches greedily: it always follows the",
            "tile that LOOKS closest to its goal. It thinks fast, but the winding wing",
            "can fool it into a much longer walk than the best route.",
        ],
    },
    {
        "name": "The Inspector",
        "teaches": "A* is optimal only while h is admissible",
        "target": 55,
        "gadgets": {"c": 2, "f": 2, "x": 1},
        "guards": [("I", [(4, 14)], 0)],
        "map": [
            "################",
            "#..............#",
            "#.############.#",
            "#.############.#",
            "#E############.V",
            "#.############.#",
            "#.############.#",
            "#..............#",
            "################",
        ],
        "intro": [
            "LEVEL 5: THE INSPECTOR",
            "The Inspector (I) uses A*: the cheapest route, with a small search.",
            "Its only weakness is its heuristic h. Fake scent (f) makes h overestimate,",
            "so A* thinks those tiles are far away and avoids them.",
        ],
    },
    {
        "name": "The Kennel",
        "teaches": "depth limits, and why iterative deepening repeats work",
        "target": 70,
        "gadgets": {"c": 3, "x": 1},
        "guards": [("N", [(1, 7), (1, 15), (5, 15), (5, 7)], 0), ("L", [(3, 20)], 5)],
        "map": [
            "#########################",
            "#.....#.........#.......#",
            "#.....#.#######.#.......#",
            "#E....D.#######.D......V#",
            "#.....#.#######.#.......#",
            "#.....#.........#.......#",
            "#########################",
        ],
        "intro": [
            "LEVEL 6: THE KENNEL",
            "The Night Watchman (N) uses iterative deepening: depth-limited search with",
            "limit 0, 1, 2, ... until it finds you. It always finds the shortest route,",
            "but it repeats so much work that it thinks for a long time first.",
            "The Leashed Dog (L) uses depth-limited search with limit 5: it cannot",
            "reach anything more than 5 steps from its post.",
        ],
    },
    {
        "name": "Full Museum",
        "teaches": "every search at once: read each guard and plan around all of them",
        "target": 180,
        "gadgets": {"c": 3, "g": 2, "f": 2, "l": 1, "x": 2},
        "guards": [("F", [(3, 7), (3, 15)], 0), ("T", [(1, 33)], 0), ("H", [(5, 24)], 0),
                   ("N", [(7, 27), (7, 33), (11, 33), (11, 27)], 0), ("I", [(9, 19)], 0),
                   ("A", [(9, 12)], 0), ("L", [(11, 5)], 5)],
        "map": [
            "###################################",
            "#.....#.........#.................#",
            "#.....#.........#.................#",
            "#E....D.........D.................#",
            "#.....#.........#.................#",
            "#.....#.........#.................#",
            "##############################.####",
            "#.......#.................#.......#",
            "#.......#....ggg..........#.......#",
            "#.......D....ggg..........D.......#",
            "#.......#....ggg..........#.......#",
            "#V......#.................#.......#",
            "###################################",
        ],
        "intro": [
            "LEVEL 7: FULL MUSEUM",
            "Every guard is on duty tonight. A noise coin is heard by many guards at once,",
            "and each one plans its own way to it with its own search.",
            "Put on the X-ray goggles before you throw, read every plan,",
            "and walk where none of them will be.",
        ],
    },
]
