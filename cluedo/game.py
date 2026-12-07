"""
The Game class ties everything together. It sets the board up, runs the turn
loop, and handles the dice, movement, suggestions, refutation and accusations.

For Part 2 this also drives the AI players and keeps every player's knowledge
base up to date after each suggestion, so both the computer players and the
human notepad always reflect what has happened at the table.

The game runs in the terminal. Players take turns in order. Human players share
the keyboard (hot seat style); AI players act on their own.
"""

import random

from . import constants
from .board import Board
from .cards import build_solution_and_hands
from .player import Player
from .knowledge import KnowledgeBase
from .ai import AIController


class Game:

    # The four directions a token can walk, as (row change, column change).
    DIRECTIONS = {
        "UP": (-1, 0),
        "DOWN": (1, 0),
        "LEFT": (0, -1),
        "RIGHT": (0, 1),
    }

    # A safety net so an all-AI game can never loop forever if, by bad luck,
    # no computer player manages to solve the murder.
    MAX_TURNS = 400

    def __init__(self):
        self.board = Board()
        self.players = []
        # character name -> ("corridor", (row, col))  or  ("room", room_name)
        self.positions = {}
        # weapon name -> room name it is currently sitting in
        self.weapon_room = {}
        self.solution = {}
        self.winner = None
        self.ai = AIController(self.board)
        self.pause_between_turns = False
        # A public record of every suggestion, which human players can read.
        self.public_log = []

    # ------------------------------------------------------------------
    #  Setting the game up
    # ------------------------------------------------------------------

    def setup(self, num_players, num_ai, pause_between_turns=False):
        """
        Create the players, deal the cards, place the tokens, and hand every
        player a knowledge base seeded with their own hand.

        The last 'num_ai' players are the computer controlled ones, so a game
        with three players and one AI has two humans followed by one AI.
        """
        self.pause_between_turns = pause_between_turns
        solution, hands = build_solution_and_hands(num_players)
        self.solution = solution

        player_numbers = list(range(1, num_players + 1))
        first_ai = num_players - num_ai  # index at which AI players begin

        for i in range(num_players):
            character = constants.CHARACTERS[i]
            is_ai = i >= first_ai
            player = Player(i + 1, character, hands[i], is_ai=is_ai)
            player.kb = KnowledgeBase(player.number, player_numbers,
                                      constants.CHARACTERS, constants.WEAPONS,
                                      constants.ROOMS)
            player.kb.learn_own_hand(player.hand)
            self.players.append(player)

        # Place every suspect token, even unplayed ones, on its start square.
        for character in constants.CHARACTERS:
            self.positions[character] = ("corridor", constants.START_POSITIONS[character])

        # Drop the weapons into six of the nine rooms at random.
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

    def active_players(self):
        """Players who can still take turns (not eliminated)."""
        return [p for p in self.players if not p.eliminated]

    def location_text(self, character):
        kind, value = self.positions[character]
        if kind == "room":
            return f"in the {value}"
        return f"out in the hallway at square {value}"

    def prompt(self, message):
        """One place every keyboard read goes through, with a clean exit on EOF."""
        try:
            return input(message)
        except EOFError:
            print("\nInput stream ended. Closing the game.")
            raise SystemExit(0)

    def pick_from_list(self, question, options):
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
        print("=" * 60)
        print("  CLUEDO: find the murderer, the weapon, and the room")
        print("=" * 60)
        humans = sum(1 for p in self.players if not p.is_ai)
        ais = sum(1 for p in self.players if p.is_ai)
        print(f"\nPlaying with {humans} human player(s) and {ais} AI player(s).")
        print("The three solution cards are sealed in the envelope.")
        print("Everything else has been dealt out. Good luck.\n")

        turn = 0
        while self.winner is None and turn < self.MAX_TURNS:
            player = self.players[turn % len(self.players)]
            turn += 1

            if player.eliminated:
                continue

            # If only one player is left standing, point it out. They can keep
            # going and solve it on their own.
            if len(self.active_players()) == 1 and len(self.players) > 1:
                print(f"\n{player} is the last detective still in the game.")

            self.take_turn(player)

            if all(p.eliminated for p in self.players):
                print("\nEveryone has been eliminated. The mystery goes unsolved.")
                break

            if self.winner is None and self.pause_between_turns:
                self.prompt("\n[Press Enter for the next turn] ")

        if self.winner is None and turn >= self.MAX_TURNS:
            print("\nThe game ran long without a solved case. Calling it here.")

        print("\nThanks for playing.")

    def take_turn(self, player):
        print("\n" + "-" * 60)
        print(f"{player}'s turn.")

        if player.is_ai:
            # The computer player handles its own turn end to end.
            self.ai.take_turn(self, player)
            return

        # A human turn, driven from the keyboard.
        self.board.render(self.positions, self.weapon_room)
        print(f"\nYour cards: {', '.join(player.hand)}")
        print(f"You are {self.location_text(player.character)}.")

        # Let the player check their notes or accuse before rolling.
        while True:
            choice = self.prompt(
                "Press Enter to roll, type NOTES to see your clue sheet, "
                "or ACCUSE: ").strip().lower()
            if choice == "notes":
                print("\n--- your clue sheet ---")
                print(player.kb.clue_sheet())
                print(self.recent_log())
                print("-----------------------")
                continue
            if choice == "accuse":
                character = self.pick_from_list(
                    "Final answer, which suspect", constants.CHARACTERS)
                weapon = self.pick_from_list("Which weapon", constants.WEAPONS)
                room = self.pick_from_list("Which room", constants.ROOMS)
                self.resolve_accusation(player, character, weapon, room)
                return
            break

        roll = self.roll_die()
        print(f"\nYou rolled a {roll}.")

        kind, _ = self.positions[player.character]
        if kind == "room":
            entered_room = self.move_from_room(player, roll)
        else:
            entered_room = self.move_in_hallway(player, roll)

        if entered_room is not None:
            self.human_suggestion(player, entered_room)

    # ------------------------------------------------------------------
    #  Human movement
    # ------------------------------------------------------------------

    def move_in_hallway(self, player, steps_left, just_left=None):
        character = player.character

        while steps_left > 0:
            row, col = self.positions[character][1]
            print(f"\nSteps left: {steps_left}. You are at square ({row}, {col}).")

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

            moved = self.try_walk(character, command, steps_left)
            if moved < 0:
                continue
            steps_left -= moved

            row, col = self.positions[character][1]
            door = self.board.door_room(row, col)
            if door == just_left:
                door = None
            if door:
                answer = self.prompt(f"Enter the {door}? (y/n): ").strip().lower()
                if answer == "y":
                    self.positions[character] = ("room", door)
                    print(f"You step into the {door}.")
                    return door

        print("Your move ends out in the hallway.")
        return None

    def try_walk(self, character, command, steps_left):
        parts = command.split()
        direction = parts[0]
        if direction not in self.DIRECTIONS:
            print("I did not understand that. Try something like RIGHT 2.")
            return -1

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
            answer = self.prompt(f"Choose an exit by number{hint}: ").strip().lower()

            if passage and answer == "p":
                self.positions[character] = ("room", passage)
                print(f"You slip through the passage into the {passage}.")
                return passage

            if answer.isdigit() and 1 <= int(answer) <= len(doors):
                cell = doors[int(answer) - 1]
                self.positions[character] = ("corridor", cell)
                remaining = steps_left - 1
                print(f"You step out to square {cell}. {remaining} step(s) left.")
                if remaining > 0:
                    return self.move_in_hallway(player, remaining, just_left=room)
                return None

            print("Please pick one of the exits listed above.")

    # ------------------------------------------------------------------
    #  Suggestions (shared between human and AI)
    # ------------------------------------------------------------------

    def apply_suggestion_tokens(self, character, weapon, room):
        """Pull the named suspect and weapon into the room being suggested."""
        self.positions[character] = ("room", room)
        self.weapon_room[weapon] = room

    def human_suggestion(self, player, room):
        print(f"\nYou are in the {room}, so you may make a suggestion.")
        character = self.pick_from_list(
            "Which suspect are you suggesting", constants.CHARACTERS)
        weapon = self.pick_from_list(
            "Which weapon do you think was used", constants.WEAPONS)

        print(f"\nYou suggest it was {character}, with the {weapon}, in the {room}.")
        self.apply_suggestion_tokens(character, weapon, room)
        print(f"{character} and the {weapon} are moved into the {room}.")
        self.resolve_refutation(player, character, weapon, room)

    def resolve_refutation(self, suggester, character, weapon, room):
        """
        Go round the other players in clockwise order. The first one holding
        any of the three suggested cards must privately show one to the
        suggester. Everyone updates their knowledge base from what they can
        see: who was skipped, and who refuted.
        """
        suggested = [character, weapon, room]
        start = self.players.index(suggester)
        order = [self.players[(start + i) % len(self.players)]
                 for i in range(1, len(self.players))]

        refuter = None
        passers = []
        shown = None

        for other in order:
            matches = other.holds_any(suggested)
            if not matches:
                passers.append(other.number)
                continue

            refuter = other
            print(f"\n{refuter.character} can refute the suggestion.")
            shown = self.reveal_card(suggester, other, matches)
            break

        # Record the result in the public log and in every knowledge base.
        if refuter is None:
            self.public_log.append(
                f"{suggester.character} suggested {character} / {weapon} / "
                f"{room}; nobody could refute.")
            print("\nNo one was able to refute the suggestion.")
            passer_numbers = [p.number for p in order]
        else:
            self.public_log.append(
                f"{suggester.character} suggested {character} / {weapon} / "
                f"{room}; {refuter.character} refuted.")
            passer_numbers = passers

        for p in self.players:
            p.kb.note_suggestion(suggester.number, suggested,
                                 refuter.number if refuter else None,
                                 passer_numbers)
        if refuter is not None and shown is not None:
            suggester.kb.note_shown_card(refuter.number, shown)

    def reveal_card(self, suggester, refuter, matches):
        """
        Hand one matching card from the refuter to the suggester, privately.
        Returns the card that was shown so the suggester's knowledge base can
        record it. How it is shown depends on who is human.
        """
        # The refuter decides which card to show when they have several.
        if refuter.is_ai:
            shown = self.ai.choose_card_to_show(matches)
        else:
            if len(matches) == 1:
                shown = matches[0]
            else:
                if not suggester.is_ai:
                    self.prompt(f"\nPass the keyboard to {refuter}, then press Enter: ")
                print(f"\n{refuter}, you hold more than one of these cards.")
                shown = self.pick_from_list("Which card will you show", matches)

        # Now actually reveal it, keeping it hidden from anyone not involved.
        if suggester.is_ai:
            # Nothing is printed for others to see; the AI simply records it.
            print(f"{refuter.character} secretly shows a card to "
                  f"{suggester.character}.")
        else:
            print("\n" * 40)  # scroll the reveal off screen for other players
            self.prompt(f"{suggester}, press Enter to see the card shown only "
                        "to you: ")
            print(f"\n{refuter.character} shows you: {shown}")
            self.prompt("Press Enter once you have noted it: ")
            print("\n" * 40)

        return shown

    # ------------------------------------------------------------------
    #  Accusations (shared between human and AI)
    # ------------------------------------------------------------------

    def resolve_accusation(self, player, character, weapon, room):
        """
        Check an accusation against the envelope. A correct one wins the game.
        A wrong one knocks the player out of active play, though they stay in
        to refute other players' suggestions.
        """
        print(f"\n{player} accuses: {character}, with the {weapon}, "
              f"in the {room}.")
        guess = {"character": character, "weapon": weapon, "room": room}

        if guess == self.solution:
            print(f"Correct! It really was {character}, with the {weapon}, "
                  f"in the {room}.")
            print(f"{player} solves the case and wins the game!")
            self.winner = player
        else:
            print("That is not what is sealed in the envelope.")
            print(f"{player} is out of active play, but still refutes "
                  "suggestions when asked.")
            player.eliminated = True

    # ------------------------------------------------------------------
    #  The shared suggestion log
    # ------------------------------------------------------------------

    def recent_log(self, count=8):
        """A short, human readable history of recent suggestions."""
        if not self.public_log:
            return "No suggestions have been made yet."
        recent = self.public_log[-count:]
        return "Recent suggestions:\n  " + "\n  ".join(recent)
