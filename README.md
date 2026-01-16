# Pac-Man (PAES) 

A compact Pac-Man recreation in Python using pygame. Includes both player-controlled mode and an AI mode (PAES AI) that uses a weighted utility function to choose moves. Classic features are implemented: pellets and power pellets, ghost personalities with BFS pathfinding, scared mode, teleport tunnels, scoring and lives.

## Features

- Player mode (keyboard controls)
- AI mode: `PAES AI` (utility-based agent)
- Ghost personalities: Blinky, Pinky, Inky, Clyde (BFS chase + heuristics)
- Power pellets that make ghosts scared and edible
- Teleport tunnels on the sides of the maze
- HUD with score, time and lives
- Simple sound support (optional)
- Results logging to `game_results.txt`

## Controls

- Arrow keys: move Pac-Man (Player mode)
- ESC: save results and return to menu
- Menu: press `1` to start Player Mode, `2` to start AI Mode

## Project structure

- `main.py` — Entry point that starts the game
- `game.py` — Main game loop, rendering, state management and sound handling
- `player.py` — `Player` class: movement, grid-alignment, teleport, drawing
- `ghost.py` — `Ghost` class: movement, BFS chase, scared mode, drawing
- `maze.py` — Maze layout and utilities (dot counting, collision checks)
- `ai_agent.py` — `AIAgent` (PAES): utility-based decision-making for Pac-Man
- `constants.py` — Tweakable game constants (tile size, speeds, scoring)
- `sounds/` — Optional audio assets (place `.ogg` files here)
- `screenshots/` — (placeholder for images)

## How it works (internals)

- Maze is represented as a 2D grid (`MAZE_LAYOUT` in `maze.py`) where cell values indicate walls, dots, power pellets and ghost house tiles.
- The `Player` aligns to tile centers and can change direction only when near a center. Movement prevents entering walls and smoothly stops at tile edges.
- Ghosts use a grid-based BFS (`find_direction_bfs` in `ghost.py`) to compute the first step toward personality-specific target tiles. When scared they choose directions that maximize distance from Pac-Man.
- Power pellet activation sets `power_mode` and triggers ghosts' scared behavior for `POWER_PELLET_DURATION` frames (see `constants.py`).
- Teleport tunnels wrap `x` position at a fixed tunnel row.

## AI overview (PAES)

`ai_agent.py` implements a utility-based agent that evaluates candidate moves using several factors and configurable weights:

- `dot_distance`: attraction to nearest dot/pellet
- `ghost_distance`: avoidance of nearby non-scared ghosts
- `power_pellet`: attraction to power pellets when not powered
- `scared_ghost`: incentive to chase scared ghosts
- `safe_path`: prefer positions with multiple escape routes
- `corners`: penalize positions with few escapes
- `continuation`: prefer continuing current direction

The agent also keeps a short memory of recent positions to detect and correct getting stuck (allows reversing direction when needed).

See `ai_agent.py` for weights and heuristics.

## Installation

1. Install Python 3.7+ (recommended)
2. Install dependencies with pip:

```bash
python3 -m pip install -r requirements.txt
```

## Running the game

From the project root (where `main.py` is located):

```bash
python3 main.py
```

Start the game from the menu and pick Player (`1`) or AI (`2`) mode.

## License

This project is licensed under the MIT License — see `LICENSE`.

## Screenshots

![alt text](screenshots/s1.png)
![alt text](screenshots/s2.png)
![alt text](screenshots/s3.png)
![alt text](screenshots/s4.png)
