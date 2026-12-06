"""
Dot and Mega Dot Sprites
"""

import arcade
from config import TILE_SIZE


class Dots:
    """small dots that pacman eats for points"""

    def __init__(self):

        self.dot_list = arcade.SpriteList()
        self.mega_dot_list = arcade.SpriteList()

    def create_dots(self, level):
        """initialize a list of dots based on board setup"""
        self.dot_list.clear()

        for row in range(level.rows):
            for col in range(level.cols):
                if level.maze[row][col] == ".":
                    x, y = level.cell_center(row, col)

                    dot_radius = max(3, int(TILE_SIZE / 3))

                    dot = arcade.SpriteCircle(dot_radius, arcade.color.YELLOW)
                    dot.center_x = x
                    dot.center_y = y

                    self.dot_list.append(dot)

        return self.dot_list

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
