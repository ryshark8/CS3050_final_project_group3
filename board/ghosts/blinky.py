"""Red ghost"""

from board.ghosts.ghost import Ghost
from config import IMAGE_DIR


class Blinky(Ghost):
    """Child class for the red ghost"""

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=IMAGE_DIR / "ghosts" / "blinky",
            level_corners=level_corners,
        )
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1] + self.height + 20
        self.mode = self.Mode.CHASE
        self.destination = None
        self.assigned_corner = "top_left"
        self.jailed = False

    def reset(self):
        """
        sends blinky back to start during respawn
        """
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1] + self.width + 20

        self.mode = self.group_mode
        self.path = None
        self.jailed = False

    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """Blinky tracks pacman exactly"""
        return pacman_pos
