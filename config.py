"""
A file for keeping global constants
"""

from pathlib import Path

# Debug constant
DEBUG = False

# absolute paths
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
FRUIT_IMG_DIR = IMAGE_DIR / "fruits"
SOUND_DIR = BASE_DIR / "sounds"
LEADERBOARD_FILE = BASE_DIR / "pacman_leaderboard.csv"


# window constants
WINDOW_WIDTH = 486
WINDOW_HEIGHT = 653 + 30  # +30 for the footer
WINDOW_TITLE = "Pac-Man"

# footer constants
FOOTER_HEIGHT = 30
LIFE_ICON_SIZE = 18
LIFE_ICON_GAP = 6

# board constants
BOARD_WIDTH = 510
BOARD_HEIGHT = 600
BOARD_SIZE = BOARD_WIDTH * BOARD_HEIGHT

# where the board is w/ respect to the window
DIFFERENCE_W = WINDOW_WIDTH - BOARD_WIDTH
DIFFERENCE_H = WINDOW_HEIGHT - BOARD_HEIGHT
BOARD_BOUNDARIES = (
    [DIFFERENCE_W // 2, WINDOW_WIDTH - (DIFFERENCE_W // 2)],
    [DIFFERENCE_H // 2, WINDOW_HEIGHT - (DIFFERENCE_H // 2)],
)

# jail coordinates
JAIL_CENTER = (253, 315)

MARGIN = 20
HEADER_HEIGHT = 55

TILE_SIZE = 9
LABEL_SIZE = 14
SCORE_SIZE = 12
LABEL_POSITION = 32
SCORE_POSITION = 50
HIGH_SCORE_POSITION = 12

LINE_COLOR = (40, 50, 255)
FILL_COLOR = (10, 10, 100)


# --------------------------------- FRUITS ----------------------------

# how long the fruit will stay on the board
FRUIT_LIFETIME = 20

# How many points each of the fruits is worth
FRUIT_POINTS = {
    "cherry": 100,
    "strawberry": 300,
    "orange": 500,
    "apple": 700,
    "melon": 1000,
    "galaxian": 2000,
    "bell": 3000,
    "key": 5000,
}


DEFAULT_FRUIT_SIZE = 20
# the sizes of each of the images, provided default does not look good
FRUIT_SIZE = {"galaxian": 25, "bell": 18, "key": 15}

# which fruit appears on what level, in order
LEVEL_FRUIT = [
    "cherry",
    "strawberry",
    "orange",
    "apple",
    "melon",
    "galaxian",
    "bell",
    "key",
]
