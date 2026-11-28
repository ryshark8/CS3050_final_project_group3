"""Orange ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost


class Clyde(Ghost):
    """class for orange ghost"""

    JAIL_TIME = 15

    def __init__(self, jail_center, level_corners):

        super().__init__(jail_center, sprite_files=Path("images/ghosts/clyde"), level_corners=level_corners)

        self.center_x = self.jail_center[0] + self.width + 15
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME

        self.destination = [self.center_x, self.jail_center[1] - 12]
        self.assigned_corner = "bottom_left"


    def get_name():
        return "Clyde"