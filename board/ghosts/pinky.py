"""pink ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost
from config import TILE_SIZE, DEBUG, IMAGE_DIR


class Pinky(Ghost):
    """class representing the pink ghost"""

    JAIL_TIME = 8
    RESET_JAIL_TIME = 4

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=IMAGE_DIR / "ghosts" / "pinky",
            level_corners=level_corners,
        )

        self.texture = self.textures[0]
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME

        self.destination = [self.center_x, self.jail_center[1] + self.height]
        self.assigned_corner = "top_right"

    def reset(self):
        """
        Sends pinky back to jail when the level is over
        """
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]

        # go back to jail on shorten timer
        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] + self.height]
        self.move_timer = 0
        self.path = None
        self.jailed = True

        if DEBUG:
            print(f"Pinky destination: {self.destination}")

    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """Pinky aims 4 tiles ahead of wherever pacman is facing"""
        # pacman_dir[1] contains either 1 or -1
        dist = pacman_dir[1] * TILE_SIZE * 4

        # get teh bounds for each of the levels
        min_x, min_y = self.level_corners["bottom_left"]
        max_x, max_y = self.level_corners["top_right"]

        if pacman_dir[0] == "x":
            target_x = pacman_pos[0] + dist

            if min_x <= target_x <= max_x:
                return (target_x, pacman_pos[1])

        else:
            target_y = pacman_pos[1] + dist

            if min_y <= target_y <= max_y:
                return (pacman_pos[0], target_y)

        return pacman_pos

        # editing the y coordinate
