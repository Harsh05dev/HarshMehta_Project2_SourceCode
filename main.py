"""
Entry point for the Cluedo game.

Run it from inside this folder with:

    python main.py

It asks how many people are playing, how many of them are computer (AI)
players, and then starts the game.
"""

from cluedo.game import Game


def ask_int(question, low, high):
    """Ask for a whole number in a range and keep asking until we get one."""
    while True:
        answer = input(question).strip()
        if answer.isdigit() and low <= int(answer) <= high:
            return int(answer)
        print(f"Please enter a whole number from {low} to {high}.")


def ask_yes_no(question):
    while True:
        answer = input(question).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer y or n.")


def main():
    print("Welcome to a terminal version of Cluedo.\n")

    num_players = ask_int("Total number of players (2-6): ", 2, 6)
    print("At least one player must be a computer (AI) player.")
    num_ai = ask_int(f"How many of those are AI players (1-{num_players}): ",
                     1, num_players)

    # Pausing between turns keeps the action readable, which is handy when an
    # AI is playing quickly or when recording the screen.
    pause = ask_yes_no("Pause between turns? (y/n): ")

    game = Game()
    game.setup(num_players, num_ai, pause_between_turns=pause)
    game.play()


if __name__ == "__main__":
    main()
