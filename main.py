"""
Entry point for the Cluedo game.

Run it from inside this folder with:

    python main.py

It will ask how many people are playing and then start the game.
"""

from cluedo.game import Game


def ask_player_count():
    """Ask how many people are at the table. Cluedo needs 2 to 6."""
    print("How many people are playing? Cluedo works with 2 to 6 players.")
    while True:
        answer = input("Number of players (2-6): ").strip()
        if answer.isdigit() and 2 <= int(answer) <= 6:
            return int(answer)
        print("Please enter a whole number from 2 to 6.")


def main():
    print("Welcome to a terminal version of Cluedo.\n")
    num_players = ask_player_count()

    game = Game()
    game.setup(num_players)
    game.play()


if __name__ == "__main__":
    main()
