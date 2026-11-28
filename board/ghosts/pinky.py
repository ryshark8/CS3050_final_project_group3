"""pink ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost


class Pinky(Ghost):
    """class representing the pink ghost"""

    JAIL_TIME = 10

    def __init__(self, jail_center, level_corners):

        super().__init__(jail_center, sprite_files=Path("images/ghosts/pinky"), level_corners=level_corners)

        self.texture = self.textures[0]
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME

        self.destination = [self.center_x, self.jail_center[1] + 12]
        self.assigned_corner = "top_right"

    def get_name():
        return "Pinky"