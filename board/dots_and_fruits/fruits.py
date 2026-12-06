"""
this is the fruit class that draws them on the board
"""

# some imports
import arcade
from config import (
    DEBUG,
    FRUIT_IMG_DIR,
    FRUIT_LIFETIME,
    FRUIT_POINTS,
    DEFAULT_FRUIT_SIZE,
    FRUIT_SIZE,
    LEVEL_FRUIT,
)


def fruit_for_level(level):
    """determine what fruit we need for each level"""
    return LEVEL_FRUIT[min(level, len(LEVEL_FRUIT) - 1)]


class Fruit(arcade.Sprite):
    """general class for fruit sprites"""

    def __init__(self, kind, x, y, size=None):
        texture = arcade.load_texture(FRUIT_IMG_DIR / f"{kind}.png")
        super().__init__(texture, center_x=x, center_y=y)
        self.kind = kind
        self.points = FRUIT_POINTS[kind]

        # scale the fruits / objects
        if size is None:
            size = FRUIT_SIZE.get(kind, DEFAULT_FRUIT_SIZE)

        # fit it to one tile
        self.scale = size / texture.width
        self.time_left = FRUIT_LIFETIME

    def update(self, delta_time: float = 1 / 60, **kwargs):
        self.time_left -= delta_time
        if self.time_left <= 0:
            # get rid of it if it has not been eaten in FRUIT_LIFETIME
            if DEBUG:
                print(f"Fruit timeout destroying {self.kind}")
            self.remove_from_sprite_lists()
