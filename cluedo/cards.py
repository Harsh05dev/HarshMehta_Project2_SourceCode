"""
Card handling: build the full deck, pull out the secret solution, and deal
whatever is left to the players.
"""

import random

from . import constants


def build_solution_and_hands(num_players):
    """
    Pick the murder at random (one suspect, one weapon, one room) and hide
    those three cards away in the envelope. Shuffle everything that is left
    and deal it around the table one card at a time.

    Returns (solution, hands):
      solution is a dict with keys "character", "weapon", "room"
      hands    is a list of card lists, one list per player
    """
    solution = {
        "character": random.choice(constants.CHARACTERS),
        "weapon": random.choice(constants.WEAPONS),
        "room": random.choice(constants.ROOMS),
    }

    # The deck is every card that is not part of the solution.
    deck = []
    deck += [c for c in constants.CHARACTERS if c != solution["character"]]
    deck += [w for w in constants.WEAPONS if w != solution["weapon"]]
    deck += [r for r in constants.ROOMS if r != solution["room"]]

    random.shuffle(deck)

    # Deal one card at a time around the table. If the deck does not split
    # evenly, the first few players just end up with one extra card, which
    # is exactly how the real game handles it.
    hands = [[] for _ in range(num_players)]
    for i, card in enumerate(deck):
        hands[i % num_players].append(card)

    return solution, hands
