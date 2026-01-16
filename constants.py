# Game Constants
SCREEN_WIDTH = 840  # 28 tiles * 30
SCREEN_HEIGHT = 1030  # 31 tiles * 30 (930) + 100 for HUD
FPS = 60

# Music Names
MUSIC_GAME = "game_music"
MUSIC_EAT = "eat_sound"
MUSIC_FAIL = "fail_music"

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
PINK = (255, 184, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
DARK_BLUE = (33, 33, 222)

# Maze dimensions
TILE_SIZE = 30
MAZE_WIDTH = 28
MAZE_HEIGHT = 31

# Game settings
PACMAN_SPEED = 3
PACMAN_POWER_SPEED = 4  # Speed when powered up
GHOST_SPEED = 2
SCARED_GHOST_SPEED = 1
POWER_PELLET_DURATION = 300  # frames (5 seconds at 60 FPS)

# Scoring
DOT_POINTS = 10
POWER_PELLET_POINTS = 50
GHOST_POINTS = 200

# Menu options
MENU_PLAYER = 1
MENU_AI = 2

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"
STATE_WIN = "win"
STATE_GAME_OVER_WAIT = 99 
