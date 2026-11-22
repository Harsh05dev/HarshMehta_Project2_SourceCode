"""
The Game class ties everything together. It sets the board up, runs the
turn loop, and handles the dice, movement, suggestions and accusations.

The whole game runs in the terminal. One person takes their turn, then
hands the keyboard to the next person, and so on. That hot seat style is
the simplest way to get two to six people playing without any networking.
"""

import random

from . import constants
from .board import Board
from .cards import build_solution_and_hands
from .player import Player


class Game:

    # The four directions a token can walk, as (row change, column change).
    DIRECTIONS = {
        "UP": (-1, 0),
        "DOWN": (1, 0),
        "LEFT": (0, -1),
        "RIGHT": (0, 1),
    }

    def __init__(self):
        self.board = Board()
        self.players = []
        # character name -> ("corridor", (row, col))  or  ("room", room_name)
        self.positions = {}
        # weapon name -> room name it is currently sitting in
        self.weapon_room = {}
        self.solution = {}
        self.winner = None

    # ------------------------------------------------------------------
    #  Setting the game up
    # ------------------------------------------------------------------

    def setup(self, num_players):
        """Create the players, deal the cards, and place every token."""
        solution, hands = build_solution_and_hands(num_players)
        self.solution = solution

        # The first N suspects in the standard order become the players.
        for i in range(num_players):
            character = constants.CHARACTERS[i]
            self.players.append(Player(i + 1, character, hands[i]))

        # Put every suspect token, even the ones nobody is playing, onto its
        # starting hallway square. The unplayed ones never move on their own
        # but they can still be dragged into a room by a suggestion.
        for character in constants.CHARACTERS:
            start = constants.START_POSITIONS[character]
            self.positions[character] = ("corridor", start)

        # Drop the weapons into rooms so they each start somewhere, one per
        # room, using six of the nine rooms picked at random.
        chosen_rooms = random.sample(constants.ROOMS, len(constants.WEAPONS))
        for weapon, room in zip(constants.WEAPONS, chosen_rooms):
            self.weapon_room[weapon] = room

    # ------------------------------------------------------------------
    #  Small helpers
    # ------------------------------------------------------------------

    def roll_die(self):
        """Roll one standard six sided die."""
        return random.randint(1, 6)

    def occupied(self, row, col):
        """True if some suspect token is already on this hallway square."""
        return ("corridor", (row, col)) in self.positions.values()

    def location_text(self, character):
        """A friendly description of where a suspect currently is."""
        kind, value = self.positions[character]
        if kind == "room":
            return f"in the {value}"
        return f"out in the hallway at square {value}"

    def prompt(self, message):
        """
        One place that every keyboard read goes through. If the input runs
        out (for example when the game is fed a script) we close down cleanly
        instead of blowing up with an EOFError.
        """
        try:
            return input(message)
        except EOFError:
            print("\nInput stream ended. Closing the game.")
            raise SystemExit(0)

    def pick_from_list(self, question, options):
        """Show a numbered menu and keep asking until a valid pick is made."""
        print(f"\n{question}?")
        for i, option in enumerate(options):
            print(f"  {i + 1}. {option}")
        while True:
            answer = self.prompt("Enter a number: ").strip()
            if answer.isdigit() and 1 <= int(answer) <= len(options):
                return options[int(answer) - 1]
            print("Please enter one of the listed numbers.")

    # ------------------------------------------------------------------
    #  The main loop
    # ------------------------------------------------------------------

    def play(self):
        """Run the game until somebody wins or everyone is eliminated."""
        print("=" * 58)
        print("  CLUEDO: find the murderer, the weapon, and the room")
        print("=" * 58)
        print("\nThe three solution cards are sealed in the envelope.")
        print("Everything else has been dealt out. Good luck.\n")

        turn = 0
        while self.winner is None:
            player = self.players[turn % len(self.players)]
            turn += 1

            if player.eliminated:
                continue

            self.take_turn(player)

            # Stop if every player left has knocked themselves out.
            if all(p.eliminated for p in self.players):
                print("\nEveryone has been eliminated. The mystery goes unsolved.")
                break

        print("\nThanks for playing.")

    def take_turn(self, player):
        """Walk a single player through their whole turn."""
        print("\n" + "-" * 58)
        print(f"{player}'s turn.")
        self.board.render(self.positions, self.weapon_room)
        print(f"\nYour cards: {', '.join(player.hand)}")
        print(f"You are {self.location_text(player.character)}.")

        # A player may take a shot at winning at the very start of their turn.
        choice = self.prompt(
            "Press Enter to roll the die, or type ACCUSE: ").strip().lower()
        if choice == "accuse":
            self.make_accusation(player)
            return

        roll = self.roll_die()
        print(f"\nYou rolled a {roll}.")

        kind, _ = self.positions[player.character]
        if kind == "room":
            entered_room = self.move_from_room(player, roll)
        else:
            entered_room = self.move_in_hallway(player, roll)

        # Ending the move inside a room always leads into a suggestion.
        if entered_room is not None:
            self.make_suggestion(player, entered_room)

    # ------------------------------------------------------------------
    #  Movement
    # ------------------------------------------------------------------

    def move_in_hallway(self, player, steps_left, just_left=None):
        """
        Walk the player around the hallways for the rest of their move.

        Returns the room they step into, or None if the turn ends while they
        are still out in a hallway. 'just_left' is the room they exited this
        same turn, if any, so we do not offer to walk straight back into it.
        """
        character = player.character

        while steps_left > 0:
            row, col = self.positions[character][1]
            print(f"\nSteps left: {steps_left}. You are at square ({row}, {col}).")

            # If we are standing on a door, point it out.
            door = self.board.door_room(row, col)
            if door == just_left:
                door = None
            if door:
                print(f"There is a door into the {door} right here.")

            command = self.prompt(
                "Move (e.g. UP 2, LEFT 1), type ENTER to go through a door, "
                "or DONE: ").strip().upper()

            if command == "DONE":
                break

            if command == "ENTER":
                if door:
                    self.positions[character] = ("room", door)
                    print(f"You step into the {door}.")
                    return door
                print("You are not standing on a door you can use.")
                continue

            # Anything else is treated as a movement command like "UP 2".
            moved = self.try_walk(character, command, steps_left)
            if moved < 0:
                # The command could not be read, so do not spend a step.
                continue
            steps_left -= moved

            # If that walk landed us on a door, offer to step inside now.
            row, col = self.positions[character][1]
            door = self.board.door_room(row, col)
            if door == just_left:
                door = None
            if door:
                answer = self.prompt(
                    f"Enter the {door}? (y/n): ").strip().lower()
                if answer == "y":
                    self.positions[character] = ("room", door)
                    print(f"You step into the {door}.")
                    return door

        print("Your move ends out in the hallway.")
        return None

    def try_walk(self, character, command, steps_left):
        """
        Carry out a command like "UP 2". Returns how many squares were
        actually walked, or -1 if the command could not be understood at all.
        Movement stops early at a wall, the edge of the board, or another
        suspect, so you never walk through anything you should not.
        """
        parts = command.split()
        direction = parts[0]
        if direction not in self.DIRECTIONS:
            print("I did not understand that. Try something like RIGHT 2.")
            return -1

        # Default to a single square if no number was given.
        count = 1
        if len(parts) > 1:
            if not parts[1].isdigit():
                print("The number of squares has to be a whole number.")
                return -1
            count = int(parts[1])

        if count == 0:
            print("That would not move you anywhere.")
            return -1
        if count > steps_left:
            print(f"You only have {steps_left} step(s) left this turn.")
            return -1

        dr, dc = self.DIRECTIONS[direction]
        row, col = self.positions[character][1]
        walked = 0
        for _ in range(count):
            nr, nc = row + dr, col + dc
            if not self.board.walkable(nr, nc):
                print("A wall blocks the way, so you stop there.")
                break
            if self.occupied(nr, nc):
                print("Another suspect is standing there, so you stop.")
                break
            row, col = nr, nc
            walked += 1

        self.positions[character] = ("corridor", (row, col))
        return walked

    def move_from_room(self, player, steps_left):
        """
        Leave the room the player is sitting in. They must pick a door to
        step out of, or take a secret passage if the room has one. A passage
        does not need any dice. Returns a room name if they land in a new
        room (through a passage), otherwise None.
        """
        character = player.character
        room = self.positions[character][1]

        print(f"\nYou start in the {room} and have to leave to move.")
        doors = self.board.doors_of(room)

        for i, cell in enumerate(doors):
            print(f"  {i + 1}. Step out to hallway square {cell}")

        passage = constants.SECRET_PASSAGES.get(room)
        if passage:
            print(f"  P. Take the secret passage straight to the {passage}")

        while True:
            hint = " or P for the passage" if passage else ""
            answer = self.prompt(
                f"Choose an exit by number{hint}: ").strip().lower()

            if passage and answer == "p":
                self.positions[character] = ("room", passage)
                print(f"You slip through the passage into the {passage}.")
                return passage

            if answer.isdigit() and 1 <= int(answer) <= len(doors):
                cell = doors[int(answer) - 1]
                # Stepping out onto the door square costs one of your steps.
                self.positions[character] = ("corridor", cell)
                remaining = steps_left - 1
                print(f"You step out to square {cell}. {remaining} step(s) left.")
                if remaining > 0:
                    return self.move_in_hallway(player, remaining, just_left=room)
                return None

            print("Please pick one of the exits listed above.")

    # ------------------------------------------------------------------
    #  Suggestions
    # ------------------------------------------------------------------

    def make_suggestion(self, player, room):
        """
        The player is in a room, so they name a suspect and a weapon. The
        room is always the one they are standing in. The named suspect and
        weapon are pulled into the room, then the other players try to
        disprove the suggestion.
        """
        print(f"\nYou are in the {room}, so you may make a suggestion.")

        character = self.pick_from_list(
            "Which suspect are you suggesting", constants.CHARACTERS)
        weapon = self.pick_from_list(
            "Which weapon do you think was used", constants.WEAPONS)

        print(f"\nYou suggest it was {character}, with the {weapon}, "
              f"in the {room}.")

        # A suggestion drags the named suspect and weapon into the room.
        self.positions[character] = ("room", room)
        self.weapon_room[weapon] = room
        print(f"{character} and the {weapon} are moved into the {room}.")

        self.resolve_refutation(player, character, weapon, room)

    def resolve_refutation(self, suggester, character, weapon, room):
        """
        Go round the other players in order. The first one holding any of the
        three suggested cards has to show one of them, privately, to the
        player who made the suggestion. The other players only learn that a
        card was shown, not which one.
        """
        suggested = [character, weapon, room]

        start = self.players.index(suggester)
        order = [self.players[(start + i) % len(self.players)]
                 for i in range(1, len(self.players))]

        for other in order:
            matches = other.holds_any(suggested)
            if not matches:
                print(f"{other} cannot disprove it.")
                continue

            print(f"\n{other} can disprove your suggestion.")
            # Keep the reveal private to the two players involved.
            self.prompt(f"Pass the keyboard to {other}, then press Enter: ")
            if len(matches) == 1:
                shown = matches[0]
            else:
                print(f"\n{other}, you hold more than one of these cards.")
                shown = self.pick_from_list(
                    "Which card will you show", matches)

            print("\n" * 40)  # scroll the reveal off screen for everyone else
            self.prompt(f"{suggester}, press Enter to see the card shown only "
                        "to you: ")
            print(f"\n{other} secretly shows you: {shown}")
            self.prompt("Press Enter once you have noted it, to hide it again: ")
            print("\n" * 40)
            return

        print("\nNo one was able to disprove your suggestion. Interesting...")

    # ------------------------------------------------------------------
    #  Accusations
    # ------------------------------------------------------------------

    def make_accusation(self, player):
        """
        An accusation is the all or nothing guess. If it matches the envelope
        the player wins. If it does not, they are out of the game, though
        they still have to show cards when other players ask.
        """
        print("\nAn accusation is all or nothing. Get it right and you win. "
              "Get it wrong and you are out.")

        character = self.pick_from_list(
            "Final answer, which suspect", constants.CHARACTERS)
        weapon = self.pick_from_list("Which weapon", constants.WEAPONS)
        room = self.pick_from_list("Which room", constants.ROOMS)

        guess = {"character": character, "weapon": weapon, "room": room}

        if guess == self.solution:
            print(f"\nCorrect! It was {character}, with the {weapon}, "
                  f"in the {room}.")
            print(f"{player} cracks the case and wins the game!")
            self.winner = player
        else:
            print("\nThat is not what is sealed in the envelope.")
            print(f"{player} is out of the game, but must still show cards "
                  "when asked.")
            player.eliminated = True
