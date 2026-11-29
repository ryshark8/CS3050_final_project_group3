"""pink ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost


class Pinky(Ghost):
    """class representing the pink ghost"""

    JAIL_TIME = 10
    RESET_JAIL_TIME = 4

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=Path("images/ghosts/pinky"),
            level_corners=level_corners,
        )

        self.texture = self.textures[0]
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME

        self.destination = [self.center_x, self.jail_center[1] + self.height]
        self.assigned_corner = "top_right"

    def reset(self):
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]

        # go back to jail on shorten timer
        self.mode = self.Mode.JAIL
        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] + self.height]
        self.move_timer = 0
