"""
A player at the table.

A player can be a human (controlled from the keyboard) or an AI (controlled by
the AIController). Either way they hold a hand of cards and a KnowledgeBase, so
the same deduction tools are available to everyone. The human just reads their
notepad with the NOTES command, while the AI reads it to decide what to do.

The player's board position is not stored here. The game keeps every suspect's
position in one place so that a suggestion can move another player's token
around without this class needing to know about it.
"""


class Player:
    def __init__(self, number, character, hand, is_ai=False):
        self.number = number        # 1, 2, 3 ... used for display and turn order
        self.character = character   # which suspect this player controls
        self.hand = hand             # the cards they were dealt
        self.is_ai = is_ai           # True for a computer controlled player
        self.eliminated = False      # True after a wrong accusation
        self.kb = None               # KnowledgeBase, attached during setup

        # Used only by AI players. The AI commits to one target room until it
        # arrives, so small dice rolls do not leave it wandering, and it keeps
        # a count of how often it has suggested in each room so it can spread
        # its questions around instead of asking about the same room forever.
        self.ai_target = None
        self.room_suggest_count = {}

    def holds_any(self, cards):
        """Return the cards from the given list that this player is holding."""
        return [c for c in cards if c in self.hand]

    def __str__(self):
        kind = "AI" if self.is_ai else "Human"
        return f"Player {self.number} ({self.character}, {kind})"
