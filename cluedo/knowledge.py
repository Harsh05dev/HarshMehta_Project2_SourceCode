"""
The knowledge base for a Cluedo player.

This is the heart of the AI side of the project. Every player, human or
computer, gets one of these. It is basically a smart version of the little
detective notepad you fill in while playing the real game. It keeps track of
three kinds of facts:

  1. cards it knows a specific player is holding,
  2. cards it knows a specific player is NOT holding,
  3. which suspects, weapons and rooms are still possible for the solution.

On top of those facts it runs a small deduction loop that keeps squeezing out
everything that logically follows, until nothing new can be worked out. That
loop is what lets the AI say things like "the only player who could refute
does not have the weapon or the room, so they must be holding the suspect, so
the suspect is not the murderer."

I went with plain Python sets and dictionaries rather than anything fancy.
They map very naturally onto "this is known" and "this is still possible,"
and they made the deduction loop easy to reason about while I was testing it.
"""


class KnowledgeBase:
    def __init__(self, owner, player_numbers, characters, weapons, rooms):
        self.owner = owner                       # the player number this KB belongs to
        self.players = list(player_numbers)      # every player number at the table

        # The three groups of cards, kept as sets so membership checks are quick.
        self.characters = set(characters)
        self.weapons = set(weapons)
        self.rooms = set(rooms)
        self.all_cards = self.characters | self.weapons | self.rooms

        # Confirmed facts about who holds what.
        self.has = {p: set() for p in self.players}    # player -> cards they definitely hold
        self.lacks = {p: set() for p in self.players}  # player -> cards they definitely do not hold

        # "Someone among this group holds at least one of these cards." Each
        # entry comes from a refutation we saw but could not fully read.
        self.constraints = []   # list of (refuter_number, frozenset_of_cards)

        # What is still possible for the envelope. These shrink over time.
        self.poss_char = set(characters)
        self.poss_weap = set(weapons)
        self.poss_room = set(rooms)

    # ------------------------------------------------------------------
    #  Taking in new information
    # ------------------------------------------------------------------

    def learn_own_hand(self, hand):
        """
        Record the cards this player was dealt. Knowing your own hand also
        means knowing, for certain, every card you do not hold, so we record
        those too. That fact is what lets a player conclude a card is in the
        envelope the moment a suggestion of theirs goes unrefuted.
        """
        hand = set(hand)
        for card in self.all_cards:
            if card in hand:
                self.has[self.owner].add(card)
            else:
                self.lacks[self.owner].add(card)
        self.deduce()

    def note_shown_card(self, player, card):
        """We were shown this exact card, so this player definitely holds it."""
        self.has[player].add(card)
        self.deduce()

    def note_suggestion(self, suggester, cards, refuter, passers):
        """
        Record a suggestion that just happened at the table.

        'passers' are the players who were asked and could not refute, so they
        hold none of the three cards. 'refuter' is the player who disproved it
        (or None if nobody could), which tells us they hold at least one of the
        three, even though we might not know which one.
        """
        for p in passers:
            self.lacks[p].update(cards)

        if refuter is not None:
            self.constraints.append((refuter, frozenset(cards)))

        self.deduce()

    # ------------------------------------------------------------------
    #  Working out everything that follows
    # ------------------------------------------------------------------

    def deduce(self):
        """
        Keep applying the deduction rules until a full pass changes nothing.
        Running it to a fixed point means the order the facts arrived in does
        not matter, which saved me a lot of headaches.
        """
        changed = True
        while changed:
            changed = False

            # Rule 1: if a player holds a card, nobody else holds it and it is
            # not the murder card.
            for holder in self.players:
                for card in list(self.has[holder]):
                    for other in self.players:
                        if other != holder and card not in self.lacks[other]:
                            self.lacks[other].add(card)
                            changed = True
                    if self._drop_from_solution(card):
                        changed = True

            # Rule 2: narrow each refutation. If a player had to refute and we
            # now know they lack all but one of the named cards, they must be
            # holding that last one.
            for refuter, cards in self.constraints:
                if any(c in self.has[refuter] for c in cards):
                    continue  # already satisfied, nothing to squeeze out
                still_possible = [c for c in cards if c not in self.lacks[refuter]]
                if len(still_possible) == 1:
                    only = still_possible[0]
                    if only not in self.has[refuter]:
                        self.has[refuter].add(only)
                        changed = True

            # Rule 3: if a category is down to one possible card, that card is
            # the murder card, so no player can be holding it.
            for possible in (self.poss_char, self.poss_weap, self.poss_room):
                if len(possible) == 1:
                    solution_card = next(iter(possible))
                    for p in self.players:
                        if solution_card not in self.lacks[p]:
                            self.lacks[p].add(solution_card)
                            changed = True

            # Rule 4: if every single player lacks a card, nobody has it, so it
            # has to be the one hidden in the envelope for its category.
            for card in self.all_cards:
                if all(card in self.lacks[p] for p in self.players):
                    if self._force_solution(card):
                        changed = True

    def _category(self, card):
        """Return the possibility set this card belongs to."""
        if card in self.characters:
            return self.poss_char
        if card in self.weapons:
            return self.poss_weap
        return self.poss_room

    def _drop_from_solution(self, card):
        """A card known to be in a hand cannot be the murder card."""
        possible = self._category(card)
        if card in possible:
            possible.discard(card)
            return True
        return False

    def _force_solution(self, card):
        """A card nobody holds must be the murder card for its category."""
        possible = self._category(card)
        if card in possible and len(possible) > 1:
            possible.clear()
            possible.add(card)
            return True
        return False

    # ------------------------------------------------------------------
    #  Reading the conclusions back out
    # ------------------------------------------------------------------

    def solution_known(self):
        """
        If all three categories are down to a single card, return that trio as
        (character, weapon, room). Otherwise return None, meaning the murder is
        not yet certain and no accusation should be made.
        """
        if len(self.poss_char) == 1 and len(self.poss_weap) == 1 and len(self.poss_room) == 1:
            return (next(iter(self.poss_char)),
                    next(iter(self.poss_weap)),
                    next(iter(self.poss_room)))
        return None

    def clue_sheet(self):
        """A plain text summary of what this player currently knows."""
        lines = []
        mine = sorted(self.has[self.owner])
        lines.append("Your cards: " + (", ".join(mine) if mine else "(none)"))

        # Cards we have confirmed are sitting in other players' hands.
        confirmed = []
        for p in self.players:
            if p == self.owner:
                continue
            for card in sorted(self.has[p]):
                confirmed.append(f"Player {p} holds {card}")
        if confirmed:
            lines.append("Confirmed elsewhere: " + "; ".join(confirmed))

        lines.append("Still possible suspect(s): " + ", ".join(sorted(self.poss_char)))
        lines.append("Still possible weapon(s): " + ", ".join(sorted(self.poss_weap)))
        lines.append("Still possible room(s): " + ", ".join(sorted(self.poss_room)))

        solution = self.solution_known()
        if solution:
            lines.append(f"SOLVED: {solution[0]}, with the {solution[1]}, "
                         f"in the {solution[2]}.")
        return "\n".join(lines)
