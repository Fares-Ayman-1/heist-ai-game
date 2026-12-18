# vault.py - Level 8 (bonus): Vault Lock. Minimax and alpha-beta pruning (Lecture 5).
#
# The game: the vault's lock has 13 pins. You and the vault's security AI take turns,
# and each turn a player pushes 1, 2 or 3 pins. The player who pushes the LAST pin wins:
# if it is you, the vault opens; if it is the AI, the alarm rings.
#
# The AI is MAX and you are MIN. A state is the number of pins left. Whose turn it is
# follows from the function we are in: max_value (the AI moves) or min_value (you move).
# max_value and min_value return (value, move), like the minimax code of Lecture 5.
# Minimax has no lab yet, so this file uses only Lab 2 Python: functions, lists, loops, a class.

BIG = 1000      # plays the role of infinity: every utility is +1 (the AI wins) or -1 (you win)


class VaultLock:
    def __init__(self):
        self.nodes = 0          # how many game states the last search looked at

    def actions(self, pins):
        moves = []
        for n in [1, 2, 3]:
            if n <= pins:
                moves.append(n)
        return moves

    #________________________________________________________________________________________________________
    # Minimax
    def max_value(self, pins):
        self.nodes += 1
        if pins == 0:
            return -1, None                 # terminal: you pushed the last pin, so the AI lost
        v, move = -BIG, None
        for a in self.actions(pins):
            v2, _ = self.min_value(pins - a)
            if v2 > v:
                v, move = v2, a
        return v, move

    def min_value(self, pins):
        self.nodes += 1
        if pins == 0:
            return 1, None                  # terminal: the AI pushed the last pin and won
        v, move = BIG, None
        for a in self.actions(pins):
            v2, _ = self.max_value(pins - a)
            if v2 < v:
                v, move = v2, a
        return v, move

    def minimax_search(self, pins):
        self.nodes = 0
        return self.max_value(pins)

    #________________________________________________________________________________________________________
    # Alpha-beta pruning: the same functions plus the bounds alpha and beta
    def ab_max_value(self, pins, alpha, beta):
        self.nodes += 1
        if pins == 0:
            return -1, None
        v, move = -BIG, None
        for a in self.actions(pins):
            v2, _ = self.ab_min_value(pins - a, alpha, beta)
            if v2 > v:
                v, move = v2, a
                alpha = max(alpha, v)
            if v >= beta:
                return v, move              # MIN above already has something better
        return v, move

    def ab_min_value(self, pins, alpha, beta):
        self.nodes += 1
        if pins == 0:
            return 1, None
        v, move = BIG, None
        for a in self.actions(pins):
            v2, _ = self.ab_max_value(pins - a, alpha, beta)
            if v2 < v:
                v, move = v2, a
                beta = min(beta, v)
            if v <= alpha:
                return v, move              # MAX above already has something better
        return v, move

    def alpha_beta_search(self, pins):
        self.nodes = 0
        return self.ab_max_value(pins, -BIG, BIG)


def play_vault():
    # returns True if you open the vault
    lines = [
        "",
        "LEVEL 8 (BONUS): VAULT LOCK",
        "The vault's lock has 13 pins. You and the security AI take turns pushing",
        "1, 2 or 3 pins. Whoever pushes the LAST pin wins. You go first.",
        "The AI plays minimax with alpha-beta pruning (Lecture 5): it looks at every",
        "possible game to the end, so it never makes a mistake. Can you still beat it?",
        "",
    ]
    for line in lines:
        print("  " + line)
    lock = VaultLock()
    pins = 13
    while True:
        print("  Pins left:", pins, "  " + "|" * pins)
        answer = input("  Push how many pins (1, 2 or 3)? ").split()
        if answer == [] or answer[0] not in ["1", "2", "3"] or int(answer[0]) > pins:
            print("  Type 1, 2 or 3 (not more than the pins left).")
            continue
        pins = pins - int(answer[0])
        if pins == 0:
            print("  You pushed the last pin. CLICK... the vault OPENS!")
            return True
        value, move = lock.minimax_search(pins)
        full = lock.nodes
        value2, move2 = lock.alpha_beta_search(pins)
        pruned = lock.nodes
        print("  Pins left:", pins, "  " + "|" * pins)
        print(f"  The AI pushes {move2}.  Minimax looked at {full} game states, alpha-beta at only {pruned},")
        print(f"  and both chose the same move ({move} and {move2}).")
        if value2 == 1:
            print("  The AI's minimax value is +1: it is sure to win from here.")
        else:
            print("  The AI's minimax value is -1: it loses if you keep playing perfectly.")
        pins = pins - move2
        if pins == 0:
            print("  The AI pushed the last pin. ALARM! The vault stays locked.")
            return False
