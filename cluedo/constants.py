"""
Static game data for the Cluedo project.

Everything that never changes while the game runs lives here: the list of
suspects and weapons, the text map of the mansion, where each room's doors
sit, the secret passages, and where every suspect starts out.

I kept all of this in one file on purpose. While I was building the
movement code I ended up tweaking the board a lot, and having one place to
change it saved me a ton of time.
"""

# The six suspects, written in the usual order the board game takes turns.
CHARACTERS = [
    "Miss Scarlett",
    "Colonel Mustard",
    "Mrs. White",
    "Reverend Green",
    "Mrs. Peacock",
    "Professor Plum",
]

# The six murder weapons.
WEAPONS = [
    "Candlestick",
    "Dagger",
    "Lead Pipe",
    "Revolver",
    "Rope",
    "Wrench",
]

# The nine rooms of the mansion.
ROOMS = [
    "Study",
    "Hall",
    "Lounge",
    "Library",
    "Dining Room",
    "Billiard Room",
    "Conservatory",
    "Ballroom",
    "Kitchen",
]

# Each room is drawn on the map using a single letter so the grid stays
# readable. This dictionary maps that letter back to the full room name.
ROOM_LETTERS = {
    "S": "Study",
    "H": "Hall",
    "L": "Lounge",
    "Y": "Library",
    "D": "Dining Room",
    "B": "Billiard Room",
    "C": "Conservatory",
    "A": "Ballroom",
    "K": "Kitchen",
}

# The mansion itself, drawn as a grid of text.
#   #        a wall. You cannot stand on it or walk through it.
#   .        a hallway square. You can walk on these.
#   a letter part of a room. You only step inside through a door.
#
# Rows are counted from the top starting at 0, columns from the left at 0.
BOARD_MAP = [
    "########################",
    "#SSSSS...HHHHHH...LLLLL#",
    "#SSSSS...HHHHHH...LLLLL#",
    "#SSSSS...HHHHHH...LLLLL#",
    "#SSSSS...HHHHHH...LLLLL#",
    "#SSSSS...HHHHHH...LLLLL#",
    "#......................#",
    "#......................#",
    "#YYYYY............DDDDD#",
    "#YYYYY............DDDDD#",
    "#YYYYY............DDDDD#",
    "#YYYYY............DDDDD#",
    "#YYYYY............DDDDD#",
    "#......................#",
    "#......................#",
    "#BBBBB.................#",
    "#BBBBB.................#",
    "#BBBBB.................#",
    "#......................#",
    "#CCCCC...AAAAAA...KKKKK#",
    "#CCCCC...AAAAAA...KKKKK#",
    "#CCCCC...AAAAAA...KKKKK#",
    "#CCCCC...AAAAAA...KKKKK#",
    "#CCCCC...AAAAAA...KKKKK#",
    "########################",
]

# Doors. A door is a hallway square that sits right beside a room. When a
# player is standing on one of these squares, they are allowed to step into
# the room it belongs to. Each entry is a list of (row, column) squares.
DOORS = {
    "Study": [(6, 3), (3, 6)],
    "Hall": [(6, 10), (6, 13)],
    "Lounge": [(6, 20), (3, 17)],
    "Library": [(10, 6), (13, 3)],
    "Dining Room": [(10, 17), (13, 20)],
    "Billiard Room": [(16, 6), (18, 3)],
    "Conservatory": [(21, 6), (18, 2)],
    "Ballroom": [(18, 10), (18, 13)],
    "Kitchen": [(18, 20), (21, 17)],
}

# The two secret passages that join opposite corners of the mansion. These
# let a player jump across the whole board in a single move with no dice
# roll needed, exactly like the corner rooms in the real game.
SECRET_PASSAGES = {
    "Study": "Kitchen",
    "Kitchen": "Study",
    "Lounge": "Conservatory",
    "Conservatory": "Lounge",
}

# Where each suspect's token sits when the game begins. They all start out
# in the hallways, just like the standing start squares on the real board.
START_POSITIONS = {
    "Miss Scarlett": (6, 17),
    "Colonel Mustard": (8, 16),
    "Mrs. White": (18, 8),
    "Reverend Green": (18, 15),
    "Mrs. Peacock": (14, 1),
    "Professor Plum": (7, 1),
}
