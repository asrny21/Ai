# SpongePop: Who Stole the Diamond?

A small detective game in Python. You are dropped into a grid of rooms, collect clues, and name the thief before your moves run out.

## What it does

`main.py` sets up the game and the command-line loop, `grid.py` builds the room graph and places items and suspects, `detective.py` holds the player state and inventory, `logic.py` is the deduction engine that checks a guess against the planted evidence, and `gui.py` renders the same game with Pygame. Rooms are connected in a graph, so moving is a traversal rather than a fixed script, and the culprit is chosen at random each run from the suspects actually present in the level.

## Stack

Python 3, Pygame for the graphical mode, Colorama for the terminal mode, NumPy for the grid.

## Run it

```bash
cd aiproject/aiproject
pip install -r requirements.txt
python main.py            # terminal mode
python main.py --gui      # Pygame window
```

## Implementation note

The game logic is deliberately separated from both front ends: `LogicEngine` decides what a guess means and returns a result object, and `main.py` and `gui.py` only render it. That is why the same deduction rules run unchanged in a terminal and in a Pygame window, and it is the reason the project is worth more than the game itself.

Note: the older README inside `aiproject/` claims BFS, DFS, A* and greedy search. Only the breadth-first room traversal is implemented here.
