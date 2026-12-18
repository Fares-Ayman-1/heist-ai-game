# Heist: Outsmart the Algorithm

A turn-based text game for an Artificial Intelligence course (AI301). You are a thief in a museum at night. Every guard is an AI agent that finds its way with a different search algorithm from the course. You can't outrun them, so you have to out-think them: learn how each algorithm searches, then use its weakness.

## Run it

Python 3, no packages to install.

```
python heist.py
```

Pick a level from the menu and press Enter at the intro. Type a command and press Enter; then every guard takes one turn.

| Key | Action |
|---|---|
| `w` `a` `s` `d` | move up / left / down / right (Enter on its own waits one turn) |
| `c` + direction | throw a noise coin, up to 6 tiles (e.g. `cd`) |
| `g` | scatter broken glass on your tile (costs 5 turns to cross) |
| `f` | drop fake scent around you |
| `l` + direction | lock the door next to you (e.g. `ls`) |
| `x` | X-ray goggles for 3 turns: shows each guard's explored tiles, frontier and planned path |
| `r` `q` `h` | restart, quit to menu, help |

## The guards

When a guard hears a coin or sees you (4 tiles straight ahead, walls block it), that tile becomes its goal. It runs its search, stands still 1 turn for every 20 tiles it expanded, then walks the path it found.

| Guard | Search | How to beat it |
|---|---|---|
| F Floodlight | BFS | fewest steps, but a big search and it walks straight over glass |
| T Tunneler | DFS | its paths can be absurdly long |
| A Accountant | UCS | always takes the cheapest path, so it goes around glass |
| H Hound | Greedy best-first | rushes at what looks closest; dead ends fool it |
| I Inspector | A* | optimal only while h is admissible; fake scent breaks that |
| L Leashed Dog | Depth-limited search | can't reach anything beyond its leash |
| N Night Watchman | Iterative deepening | repeats its search deeper and deeper, so it stands still thinking |

## Levels

1. **Night Shift**: BFS and the noise coin
2. **The Long Gallery**: DFS is not optimal
3. **Glass Hall**: fewest steps is not the cheapest path (UCS)
4. **Dead-End Wing**: Greedy is fast but not optimal
5. **The Inspector**: A* and admissible heuristics
6. **The Kennel**: depth limits, and why iterative deepening repeats work
7. **Full Museum**: all seven guards at once
8. **Vault Lock** (bonus): beat a minimax AI with alpha-beta pruning at a pin-pushing game

Each level gives up to 3 stars: escape with the diamond, never be seen, and finish within the turn target. With X-ray on, a coin heard by two or more guards asks you to predict which one arrives first, for a bonus point.

## Code

The course rule was that the game may only use what the lab sections teach: basic Python, the `Graph` class with BFS and DFS, and UCS. No libraries are imported. BFS, DFS, UCS, Greedy and A* share one search loop: only `pop()` or `pop(0)` and the sort key change (Greedy sorts by h, A* by g + h). Depth-limited search and iterative deepening are the DFS loop with a depth limit.

| File | What it holds |
|---|---|
| `graph.py` | the lab `Graph` class and all seven searches |
| `guards.py` | the `Guard` class and one subclass per guard |
| `levels.py` | the museum maps |
| `vault.py` | minimax and alpha-beta for the bonus level |
| `heist.py` | the game loop, gadgets and screen |
| `check_algorithms.py` | runs every search on the lab's example graph and prints PASS/FAIL |
| `WALKTHROUGH.txt` | 3-star solutions for every level (spoilers) |

Run the checks with:

```
python check_algorithms.py
```
