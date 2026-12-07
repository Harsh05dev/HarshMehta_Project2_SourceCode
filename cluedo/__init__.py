"""
Cluedo game package.

Split into a few small modules so each part is easy to find:
  constants.py  - all the fixed game data (suspects, weapons, the map)
  board.py      - questions about the mansion map (walls, doors, rooms)
  cards.py      - building the deck and dealing the hands
  knowledge.py  - a player's knowledge base and the deduction loop
  ai.py         - the computer controlled player
  player.py     - one player at the table
  game.py       - the actual turn by turn game loop
"""
