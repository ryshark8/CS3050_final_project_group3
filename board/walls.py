"""Class for representing the walls of the board"""

import arcade
from config import LINE_COLOR


class Wall(arcade.SpriteSolidColor):
    """walls of the board"""

    def __init__(self, x, y, tile_size):

        super().__init__(
            width=tile_size + 4,
            height=tile_size + 4,
            color=LINE_COLOR,
            center_x=x,
            center_y=y,
        )


class GhostWall(arcade.SpriteSolidColor):
    """class for the small wall that guards the jail"""

    def __init__(self, x, y, tile_size):

        super().__init__(
            width=tile_size,
            height=tile_size / 4,
            color=LINE_COLOR,
            center_x=x,
            center_y=y,
        )


def build_walls(maze, tile_size, cell_center):
    """intialize sprite list of walls based on board setup"""
    wall_list = arcade.SpriteList(use_spatial_hash=True)
    ghost_wall_list = arcade.SpriteList()

    for row in range(len(maze)):
        for col in range(len(maze[row])):
            tile = maze[row][col]
            x, y = cell_center(row, col)

            if tile == "#":
                wall = Wall(x, y, tile_size)
                wall_list.append(wall)

            elif tile == "-":
                ghost_wall = GhostWall(x, y, tile_size)
                ghost_wall_list.append(ghost_wall)

    return wall_list, ghost_wall_list
