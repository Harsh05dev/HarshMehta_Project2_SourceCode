"""
A small data holder for one player sitting at the table.

The player's board position is not stored here. The game keeps every
suspect's position in one place so that a suggestion can move another
player's token around without this class needing to know about it.
"""


class Player:
    def __init__(self, number, character, hand):
        self.number = number        # 1, 2, 3 ... used for display
        self.character = character   # which suspect this player controls
        self.hand = hand             # the cards they were dealt
        self.eliminated = False      # becomes True after a wrong accusation

    def holds_any(self, cards):
        """Return the cards from the given list that this player is holding."""
        return [c for c in cards if c in self.hand]

    def __str__(self):
        return f"Player {self.number} ({self.character})"
