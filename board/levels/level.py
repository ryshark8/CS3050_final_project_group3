"""
File for Level Class
Calculates board dimensions for a specific level and
has cell center function
"""

from config import (
    TILE_SIZE,
    MARGIN,
    HEADER_HEIGHT,
    DEBUG,
)


class Level:
    """general class that represents a single level"""

    def __init__(self, maze, name="level"):
        self.maze = maze
        self.rows = len(self.maze)
        self.cols = max(len(row) for row in self.maze)
        self.maze = [row.ljust(self.cols)[: self.cols] for row in self.maze]
        self.board_width = self.cols * TILE_SIZE + TILE_SIZE
        self.board_height = self.rows * TILE_SIZE
        self.screen_width = self.board_width
        self.screen_height = self.board_height + HEADER_HEIGHT + 2 * MARGIN

        if DEBUG:
            print(
                f"[{name}] Rows: {self.rows}, Columns: {self.cols}, "
                f"Screen: {self.screen_width}x{self.screen_height}"
            )

    # Convert grid coordinates to screen coordinates
    def cell_center(self, row, col):
        """coordinates of the center of the cell"""
        # Find horizontal center of tile
        x = (col + 1) * TILE_SIZE
        # Find vertical center of tile
        y = (self.rows - row) * TILE_SIZE
        return x, y

    def find_tile(self, char):
        """Returns the screen (x, y) coordinates for a specific char in the maze"""
        for row, line in enumerate(self.maze):
            col = line.find(char)
            if col != -1:
                return self.cell_center(row, col)
        return None

    def find_jail_center(self):
        """returns the coordinates of the center of the jail"""
        return self.find_tile("*")

    def calculate_corners(self):
        """returns the position of each corner of the board"""
        corners = {
            "top_left": (TILE_SIZE * 3, self.board_height - (TILE_SIZE * 3)),
            "top_right": (
                self.board_width - (TILE_SIZE * 3),
                self.board_height - (TILE_SIZE * 3),
            ),
            "bottom_left": (TILE_SIZE * 3, TILE_SIZE * 3),
            "bottom_right": (self.board_width - (TILE_SIZE * 3), TILE_SIZE * 3),
        }

        if DEBUG:
            print(f"corners: {corners}")

        return corners
