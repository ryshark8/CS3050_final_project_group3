"""Blue ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost
from config import TILE_SIZE


class Inky(Ghost):
    """Class representing blue ghost"""

    JAIL_TIME = 5
    RESET_JAIL_TIME = 2

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=Path("images/ghosts/inky"),
            level_corners=level_corners,
        )

        self.center_x = self.jail_center[0] - (self.width + 15)
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME
        self.path_calculations = 0

        self.destination = [self.center_x, self.jail_center[1] - self.height]

        # calculating the assigned corner, Inky's is bottom right
        self.assigned_corner = "bottom_right"

    def reset(self):
        self.center_x = self.jail_center[0] - (self.width + 15)
        self.center_y = self.jail_center[1]

        self.mode = self.Mode.JAIL
        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] - self.height]
        self.move_timer = 0
