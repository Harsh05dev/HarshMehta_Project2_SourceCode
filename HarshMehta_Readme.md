# Cluedo (Clue) - Project 2

A text based version of the classic murder mystery board game Cluedo, written
in Python for CS670 (Intro to Artificial Intelligence). You play it right in
the terminal. Two to six players move around the mansion, gather clues, and try
to work out who did it, with what, and where.

For Part 2 the game includes a computer controlled (AI) detective. The AI keeps
its own knowledge base, makes logical deductions from the suggestions and
refutations it sees, and only accuses once it has the answer narrowed down to a
single suspect, weapon and room. You can play with any mix of human and AI
players, including an all AI game that plays itself start to finish.

Author: Harsh Mehta

**GitHub:** https://github.com/Harsh05dev/HarshMehta_Project2_SourceCode

## What you need

Python 3.8 or newer. There are no outside libraries to install and nothing to
download. The game only uses the Python standard library.

Check your Python version with:

```
python --version
```

If it prints `Python 3.8` or higher you are set. On some systems the command is
`python3` instead of `python`.

## How to run it

1. If you pulled this from version control, clone the repository first. If you
   just have the zip, unzip it anywhere and skip this step.

   ```
   git clone https://github.com/Harsh05dev/HarshMehta_Project2_SourceCode.git
   ```

2. Open a terminal and move into the source code folder (the one that holds
   `main.py`).

   ```
   cd HarshMehta_Project2_SourceCode
   ```

3. Start the game.

   ```
   python main.py
   ```

   (Use `python3 main.py` if `python` points at an older version.)

The game then asks three quick questions:

- how many players there are in total (2 to 6),
- how many of those are computer (AI) players (at least one),
- whether to pause between turns (handy for reading along or recording).

To watch the AI play on its own, pick the same number for total players and AI
players, for example 3 players and 3 AI players.

## How the game works

### The board

The mansion is drawn as a grid:

- `#` is a wall. You cannot stand on it or walk through it.
- `.` is a hallway square. You can walk on these.
- A letter is part of a room. You only step inside a room through a door.
- A number (1 to 6) is a player standing in the hallway. The legend under the
  board says which number is which suspect.

Suspects and weapons that are inside rooms are listed under the board.

The nine rooms are the Study, Hall, Lounge, Library, Dining Room, Billiard
Room, Conservatory, Ballroom and Kitchen. Two secret passages connect opposite
corners: Study to Kitchen, and Lounge to Conservatory. Taking a passage moves
you across the board with no dice roll.

### Taking a turn (human players)

At the start of your turn you can:

- press Enter to roll the die and move,
- type `NOTES` to see your clue sheet and the log of suggestions so far,
- type `ACCUSE` to name all three solution cards.

After rolling, you move with commands like `RIGHT 2`, `UP 1`, `LEFT 3` or
`DOWN 2`. Movement stops at walls, the edge of the board and other players.
When you are on a door you can type `ENTER` (or answer yes when asked) to step
inside, which ends your move and starts a suggestion. If you begin your turn in
a room, you pick a door to leave by, or take a secret passage.

### Suggestions

When you enter a room you suggest a suspect and a weapon, with the room being
the one you are in. The named suspect and weapon are moved into the room. Then,
going clockwise, the first other player who holds any of the three named cards
privately shows you one of them. If nobody can, the suggestion stands, which is
a strong clue.

### Accusations

Type `ACCUSE` at the start of a turn and name all three cards. If you are right
you win. If you are wrong you are out of active play: you can no longer move,
suggest or win, but you still have to show cards to refute other players.

### The AI player

Computer players take their turns automatically. Each one keeps a knowledge
base and uses it to decide where to move, what to suggest, and when it is sure
enough to accuse. You will see the AI roll, move, suggest and (once it has
deduced the answer) accuse and win.

## File layout

```
HarshMehta_Project2_SourceCode/
    main.py              Starting point. Run this to play.
    HarshMehta_Readme.md This file.
    cluedo/
        __init__.py      Marks the folder as a Python package.
        constants.py     Fixed data: suspects, weapons, the map, doors,
                         secret passages, and starting positions.
        board.py         Answers questions about the map and prints the board.
        cards.py         Builds the deck, picks the solution, deals the hands.
        knowledge.py     The knowledge base and the deduction loop.
        ai.py            The computer player: movement, suggestions, accusations.
        player.py        Holds one player's hand, knowledge base and status.
        game.py          The game engine that ties everything together.
```

## A few notes

- The game is built for a shared keyboard. When a card is shown to one human
  player, the screen clears so the others do not see it.
- An all AI game is a good way to see the deduction in action, and it always
  ends with a correct accusation.
- No internet connection or external package is needed at any point.
