"""
The Board class wraps the text map and answers questions about it: is this
square a wall, is it a door, which room does a letter belong to, and so on.

The turn logic in game.py leans on these helpers instead of reading the raw
map directly, which keeps the movement code a lot cleaner.
"""

from . import constants


class Board:
    def __init__(self):
        self.grid = constants.BOARD_MAP
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])

        # Build a quick lookup from a hallway square to the room it opens
        # into, so checking "am I standing on a door?" is a single lookup.
        self.door_lookup = {}
        for room, cells in constants.DOORS.items():
            for cell in cells:
                self.door_lookup[cell] = room

    def in_bounds(self, row, col):
        """True if the square is actually on the board."""
        return 0 <= row < self.rows and 0 <= col < self.cols

    def cell(self, row, col):
        """The raw character at a square."""
        return self.grid[row][col]

    def is_wall(self, row, col):
        return self.cell(row, col) == "#"

    def is_hallway(self, row, col):
        return self.cell(row, col) == "."

    def room_at(self, row, col):
        """Return the room name if this square is inside a room, else None."""
        return constants.ROOM_LETTERS.get(self.cell(row, col))

    def door_room(self, row, col):
        """If this square is a door, return the room it leads to, else None."""
        return self.door_lookup.get((row, col))

    def doors_of(self, room):
        """All the door squares that belong to a given room."""
        return constants.DOORS[room]

    def walkable(self, row, col):
        """You can stand on a square only if it is an in bounds hallway."""
        return self.in_bounds(row, col) and self.is_hallway(row, col)

    def render(self, positions, weapon_room):
        """
        Print the map with the suspect tokens drawn on top of it.

        Suspects out in a hallway show up as a number on the grid. Suspects
        and weapons that are inside a room are listed underneath instead,
        because a room covers several squares and a single number on it
        would be confusing.
        """
        # Give every suspect a stable single digit label (1 through 6).
        labels = {name: str(i + 1) for i, name in enumerate(constants.CHARACTERS)}

        # Work out which hallway squares currently have a token on them.
        hallway_tokens = {}
        for name, location in positions.items():
            kind, value = location
            if kind == "corridor":
                hallway_tokens[value] = labels[name]

        print()
        for r in range(self.rows):
            line = []
            for c in range(self.cols):
                if (r, c) in hallway_tokens:
                    line.append(hallway_tokens[(r, c)])
                else:
                    line.append(self.grid[r][c])
            print("".join(line))

        # A legend so the numbers on the grid mean something.
        print("\nSuspects: " + "   ".join(
            f"{labels[name]}={name}" for name in constants.CHARACTERS))

        # List who and what is sitting in each room right now.
        for room in constants.ROOMS:
            here = [name for name, loc in positions.items()
                    if loc == ("room", room)]
            weapons_here = [w for w, rm in weapon_room.items() if rm == room]
            if here or weapons_here:
                parts = []
                if here:
                    parts.append("suspects: " + ", ".join(here))
                if weapons_here:
                    parts.append("weapons: " + ", ".join(weapons_here))
                print(f"  {room}: " + "; ".join(parts))
