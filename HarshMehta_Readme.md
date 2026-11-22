# Cluedo (Clue) - Project 2 Part 1

A text based version of the classic murder mystery board game Cluedo, written
in Python. You play it right in
the terminal. Two to six people share one keyboard and take turns moving around
the mansion, gathering clues, and trying to work out who did it, with what, and
where.

Author: Harsh Mehta

**GitHub:** https://github.com/Harsh05dev/HarshMehta_Project2_SourceCode

## What you need

All you need is Python 3.8 or newer. There are no outside libraries to install,
nothing to download, and no setup beyond having Python on your machine. The game
only uses the standard library (`random`).

You can check your Python version with:

```
python --version
```

If that prints something like `Python 3.8` or higher you are good to go. On some
systems the command is `python3` instead of `python`.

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

   (Use `python3 main.py` if `python` points at an older version on your system.)

That is it. The game asks how many people are playing and then begins.

## How the game works

### Setting up

When the game starts it builds the mansion, places all six suspects on their
starting squares, scatters the weapons into rooms, and then does the important
part: it secretly picks one suspect, one weapon, and one room as the solution
and locks those three cards away in the envelope. Every other card is shuffled
and dealt out evenly among the players. The whole point of the game is to figure
out which three cards are in the envelope.

### The board

The mansion is drawn as a grid. Here is what the symbols mean:

- `#` is a wall. You cannot stand on it or walk through it.
- `.` is a hallway square. You can walk on these.
- A letter is part of a room. You only step inside a room through a door.
- A number (1 to 6) is a suspect standing in the hallway. The legend under the
  board tells you which number is which suspect.

Suspects and weapons that are inside rooms are listed in a short summary under
the board instead of being drawn on the grid, since a room covers several
squares.

The nine rooms are the Study, Hall, Lounge, Library, Dining Room, Billiard Room,
Conservatory, Ballroom, and Kitchen. Two secret passages connect opposite
corners: the Study joins the Kitchen, and the Lounge joins the Conservatory.
Taking a passage moves you across the whole board without needing a dice roll.

### Taking a turn

On your turn you first get the choice to press Enter to roll, or to type
`ACCUSE` if you think you have solved it.

If you roll, you get a number from one to six and that many steps to spend.

- Out in the hallway you move with commands like `RIGHT 2`, `UP 1`, `LEFT 3`, or
  `DOWN 2`. You move horizontally or vertically only. The game stops you at
  walls, at the edge of the board, and at squares where another suspect is
  already standing, so you never move anywhere you are not allowed to.
- When you are standing on a door, the game offers to let you step inside. You
  can also type `ENTER` while on a door.
- Stepping into a room ends your movement for the turn.
- If you start your turn already inside a room, you pick a door to step back out
  of, or take a secret passage if the room has one.
- You can type `DONE` to end your movement early.

### Making a suggestion

The moment you enter a room you make a suggestion: you name a suspect and a
weapon, and the room is always the one you are standing in. For example, "it was
Colonel Mustard, with the Revolver, in the Study."

Two things happen right away. The suspect you named and the weapon you named are
both pulled into your room, exactly like the real board game. Then the other
players, going around the table, try to disprove you. The first player who holds
any one of the three cards you named has to show one of them to you, privately.
The other players only see that a card was shown, not which one. If nobody can
disprove the suggestion, that is a strong clue.

### Making an accusation

When you are confident, type `ACCUSE` at the start of your turn and name all
three cards. If you are right, you win the game. If you are wrong, you are out,
although you still have to show your cards when other players make suggestions.

## File layout

```
HarshMehta_Project2_SourceCode/
    main.py              Starting point. Run this to play.
    HarshMehta_Readme.md This file.
    cluedo/
        __init__.py      Marks the folder as a Python package.
        constants.py     All the fixed data: suspects, weapons, the map,
                         doors, secret passages, and starting positions.
        board.py         Answers questions about the map (walls, doors, rooms)
                         and prints the board.
        cards.py         Builds the deck, picks the secret solution, and deals
                         the hands.
        player.py        Holds one player's character and cards.
        game.py          The game engine: turns, dice, movement, suggestions,
                         refutation, and accusations.
```

## A few notes

- The game is designed for a shared keyboard. When a card is being shown to one
  player privately, the screen clears so the other players at the table do not
  accidentally see it.
- I tested the setup, the board and wall logic, movement, suggestions with token
  movement and refutation, the secret passages, and both correct and wrong
  accusations before putting this together.
- No internet connection or external package is required at any point.
