"""
Dot Sprites
"""

import arcade
from config import TILE_SIZE


class MegaDot:
    """large dots that put ghosts into scared mode"""
    def __init__(self):

        self.mega_dot_list = arcade.SpriteList()

    def create_mega_dots(self, level):
        """intialize a list of megadots based of the board setup"""
        self.mega_dot_list.clear()

        for row in range(level.rows):
            for col in range(level.cols):
                if level.maze[row][col] == "@":
                    x, y = level.cell_center(row, col)

                    dot_radius = max(6, int(TILE_SIZE / 3))

                    dot = arcade.SpriteCircle(dot_radius, arcade.color.YELLOW)
                    dot.center_x = x
                    dot.center_y = y

                    self.mega_dot_list.append(dot)

        return self.mega_dot_list
