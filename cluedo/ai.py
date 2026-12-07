"""
The computer controlled player.

The AIController decides what a computer player does on its turn. It leans on
that player's KnowledgeBase for everything it knows and uses it to make three
kinds of decision:

  Movement    - head for a room that is still a suspect for the murder, so the
                AI can make a useful suggestion there. It walks the board with
                a breadth first search so it always takes a sensible path.
  Suggestions - name a suspect and weapon the AI is still unsure about, so the
                reply (a shown card, or nobody refuting) teaches it something.
  Accusations - only ever made once the knowledge base has the murder narrowed
                down to exactly one suspect, one weapon and one room. The AI
                never guesses.

I kept the strategy deliberately simple and readable. It is not trying to be a
perfect player, it is trying to clearly show knowledge driving decisions,
which is the point of this part of the project.
"""

import random
from collections import deque

from . import constants


class AIController:
    def __init__(self, board):
        self.board = board

    # ------------------------------------------------------------------
    #  The AI's whole turn
    # ------------------------------------------------------------------

    def take_turn(self, game, player):
        kb = player.kb
        kb.deduce()

        # If the notepad already points at a single answer, go for the win.
        solution = kb.solution_known()
        if solution:
            print(f"{player} is confident and makes an accusation.")
            game.resolve_accusation(player, solution[0], solution[1], solution[2])
            return

        roll = game.roll_die()
        print(f"{player} rolls a {roll}.")

        before = game.positions[player.character]
        target = self.pick_target_room(game, player, kb)
        entered = self.navigate(game, player, roll, target)

        if entered is not None:
            self.make_suggestion(game, player, entered, kb)
        else:
            # If the AI made no headway (usually another token blocking a
            # narrow hallway), drop the target and take a few random steps to
            # break the jam, so the game never grinds to a halt.
            after = game.positions[player.character]
            if after == before and after[0] == "corridor":
                player.ai_target = None
                self._wander(game, player, roll)
            print(f"{player} ends the move still out in the hallway.")

    # ------------------------------------------------------------------
    #  Choosing where to go
    # ------------------------------------------------------------------

    def pick_target_room(self, game, player, kb):
        """
        Aim for a room that is still a possible murder room, since those are the
        most useful places to make a suggestion.

        Two things keep this from wandering. First, once the AI commits to a
        target it sticks with it until it arrives, so a run of small dice rolls
        cannot leave it bouncing between two equally close rooms. Second, when
        it does need a fresh target it favours the candidate room it has asked
        about least, so its questions spread across the mansion.
        """
        candidates = sorted(kb.poss_room) if kb.poss_room else list(constants.ROOMS)
        current = game.positions[player.character]
        current_room = current[1] if current[0] == "room" else None

        # Keep heading to a committed target until we actually get there.
        if player.ai_target in candidates and player.ai_target != current_room:
            return player.ai_target

        # Otherwise pick a new target: the least asked about candidate, with
        # the closest one winning any tie.
        options = [r for r in candidates if r != current_room] or candidates
        start = self._start_cell(game, player)

        def score(room):
            path = self._path_to_room(game, start, room)
            distance = len(path) if path else 9999
            return (player.room_suggest_count.get(room, 0), distance)

        player.ai_target = min(options, key=score)
        return player.ai_target

    def _start_cell(self, game, player):
        """Where a path should start from (a room is treated as its first door)."""
        location = game.positions[player.character]
        if location[0] == "corridor":
            return location[1]
        # Starting inside a room: use that room's first door as the launch point.
        return self.board.doors_of(location[1])[0]

    # ------------------------------------------------------------------
    #  Actually moving
    # ------------------------------------------------------------------

    def navigate(self, game, player, roll, target):
        """
        Move the AI toward the target room. Returns the room it enters, or None
        if it runs out of steps while still in the hallway.
        """
        character = player.character
        location = game.positions[character]

        # Leaving a room first, if that is where the turn started.
        if location[0] == "room":
            room = location[1]
            passage = constants.SECRET_PASSAGES.get(room)
            if passage == target:
                game.positions[character] = ("room", target)
                print(f"{player} takes the secret passage into the {target}.")
                return target
            # Step out of the door that best heads toward the target.
            door = self._best_exit_door(game, room, target)
            game.positions[character] = ("corridor", door)
            roll -= 1
            print(f"{player} leaves the {room}.")
            if roll <= 0:
                return None

        # Walk along the planned path through the hallways.
        start = game.positions[character][1]
        path = self._path_to_room(game, start, target)
        if not path:
            return None

        steps = min(roll, len(path))
        reached_door = False
        for i in range(steps):
            nr, nc = path[i]
            if game.occupied(nr, nc):
                break  # another token is in the way, so stop here
            game.positions[character] = ("corridor", (nr, nc))
            if i == len(path) - 1:
                reached_door = True

        if reached_door:
            game.positions[character] = ("room", target)
            print(f"{player} enters the {target}.")
            return target
        return None

    def _best_exit_door(self, game, room, target):
        """Pick the door of 'room' that starts the shortest walk to the target."""
        best, best_len = None, None
        for door in self.board.doors_of(room):
            path = self._path_to_room(game, door, target)
            length = len(path) if path else 9999
            if best is None or length < best_len:
                best, best_len = door, length
        return best

    def _path_to_room(self, game, start, room):
        """
        Breadth first search across the hallway squares from 'start' to the
        nearest door of 'room'. Returns the list of squares to step onto, not
        including the start square, or None if there is no route.

        Squares that currently hold another suspect are treated as blocked, so
        the AI naturally routes around traffic instead of stopping dead behind
        it.
        """
        doors = set(self.board.doors_of(room))
        if start in doors:
            return [start]

        frontier = deque([start])
        came_from = {start: None}
        while frontier:
            cell = frontier.popleft()
            if cell in doors:
                # Rebuild the path back to the start.
                path = []
                while cell is not None and cell != start:
                    path.append(cell)
                    cell = came_from[cell]
                path.reverse()
                return path
            r, c = cell
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxt = (r + dr, c + dc)
                if nxt in came_from or not self.board.walkable(*nxt):
                    continue
                # Allow a destination door even if occupied; avoid other
                # occupied squares so we go around them.
                if game.occupied(*nxt) and nxt not in doors:
                    continue
                came_from[nxt] = cell
                frontier.append(nxt)
        return None

    def _wander(self, game, player, roll):
        """Take up to 'roll' random valid steps to escape a traffic jam."""
        character = player.character
        for _ in range(roll):
            location = game.positions[character]
            if location[0] != "corridor":
                break
            r, c = location[1]
            moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            random.shuffle(moves)
            stepped = False
            for dr, dc in moves:
                nr, nc = r + dr, c + dc
                if self.board.walkable(nr, nc) and not game.occupied(nr, nc):
                    game.positions[character] = ("corridor", (nr, nc))
                    stepped = True
                    break
            if not stepped:
                break

    # ------------------------------------------------------------------
    #  Making a suggestion
    # ------------------------------------------------------------------

    def make_suggestion(self, game, player, room, kb):
        """
        Suggest a suspect and weapon the AI is still unsure about. Asking about
        unknowns is what produces useful answers; asking about cards it already
        holds would teach it nothing.
        """
        character = self._pick_unknown(kb.poss_char, constants.CHARACTERS, player.hand)
        weapon = self._pick_unknown(kb.poss_weap, constants.WEAPONS, player.hand)

        print(f"{player} is in the {room} and suggests: {character}, "
              f"with the {weapon}, in the {room}.")
        game.apply_suggestion_tokens(character, weapon, room)
        game.resolve_refutation(player, character, weapon, room)

        # Remember we have asked about this room, and release the target so
        # next turn the AI heads somewhere new.
        player.room_suggest_count[room] = player.room_suggest_count.get(room, 0) + 1
        player.ai_target = None

    def _pick_unknown(self, possible, full_list, own_hand):
        """
        Prefer a card that is still a murder suspect and not in the AI's own
        hand. Fall back gracefully so this always returns something valid.
        """
        # Sort before choosing so that, for a given random seed, the whole
        # game plays out the same way every time. That made testing and the
        # recorded demo far easier to reproduce.
        pool = sorted(c for c in possible if c not in own_hand)
        if not pool:
            pool = sorted(c for c in full_list if c not in own_hand)
        if not pool:
            pool = list(full_list)
        return random.choice(pool)

    # ------------------------------------------------------------------
    #  Refuting someone else (the AI's choice of which card to show)
    # ------------------------------------------------------------------

    def choose_card_to_show(self, matches):
        """
        When the AI is the one refuting and holds more than one of the named
        cards, it shows the first match in a fixed order. Being consistent
        about this leaks slightly less information than showing one at random.
        """
        return matches[0]
