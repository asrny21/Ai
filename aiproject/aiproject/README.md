# Sponge Pop: AI Detective of Bikini Bottom

An interactive detective game where you play as Sponge Pop, an AI-powered detective navigating through Bikini Bottom to solve mysteries through logical deduction and clue collection.

## Game Overview

In Sponge Pop, you navigate through Bikini Bottom represented by a 5x5 grid. Each location may contain:
- Clues that provide logical hints about the culprit
- Suspects from the Bikini Bottom universe
- Empty spaces for free movement

The goal is to collect clues, use logical reasoning to eliminate suspects, and correctly identify the guilty party.

## Features

- 5x5 grid-based map with various Bikini Bottom locations
- Multiple suspects (Patrick Star, Sandy Cheeks, Squidward Tentacles, Mr. Krabs, Mrs. Puff, Plankton)
- Logical clue system tied to suspects' traits
- AI-powered movement using four different search algorithms:
  - Breadth-First Search (BFS)
  - Depth-First Search (DFS)
  - A* Search
  - Greedy Best-First Search
- Interactive command-line interface and GUI mode
- Logical deduction system for suspect elimination

## Installation

1. Clone this repository
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## How to Play

1. Run the game:
```bash
python main.py
```

2. Choose an algorithm (optional):
```bash
python main.py --algorithm bfs  # Options: bfs, dfs, astar, greedy
```

3. Use the following commands to play:
   - `move [direction]`: Move in a direction (up/down/left/right)
   - `auto [clue/suspect]`: Use AI algorithm to find the nearest clue or suspect
   - `look`: Examine the current location
   - `collect`: Collect a clue in the current location
   - `interrogate`: Question a suspect in the current location
   - `accuse [suspect_name]`: Make an accusation
   - `status`: Show investigation status
   - `algorithm`: Show the current pathfinding algorithm
   - `quit`: Exit the game

## Game Rules

1. Sponge Pop must collect at least 3 clues before making an accusation
2. Each clue provides logical information about the culprit's traits
3. Use logical deduction to eliminate suspects who don't match the clues
4. Making a wrong accusation allows Sponge Pop to continue investigating
5. The game ends when the correct suspect is accused

## Project Structure

- `main.py`: Main game loop and interface
- `grid.py`: Grid/map implementation with Bikini Bottom locations
- `detective.py`: Sponge Pop character class with AI pathfinding algorithms
- `logic.py`: Logical deduction engine
- `gui.py`: Graphical user interface (optional mode)

## AI Pathfinding Algorithms

- **Breadth-First Search (BFS)**: Explores all neighbors at the present depth before moving to nodes at the next depth level. Optimal for finding the shortest path.
- **Depth-First Search (DFS)**: Explores as far as possible along each branch before backtracking. Uses less memory than BFS.
- **A* Search**: Combines the advantages of BFS and greedy search using a heuristic. Optimal when the heuristic is admissible.
- **Greedy Best-First Search**: Always expands the node that seems closest to the goal based on the heuristic.

## Contributing

Feel free to submit issues and enhancement requests! 