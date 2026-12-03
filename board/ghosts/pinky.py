"""pink ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost
from config import TILE_SIZE, DEBUG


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
        """
        Sends pinky back to jail when the level is over
        """
        self.center_x = self.jail_center[0]
        self.center_y = self.jail_center[1]

        # go back to jail on shorten timer
        self.mode = self.Mode.JAIL
        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] + self.height]
        self.move_timer = 0
        self.path = None
        
        if DEBUG:
            print(f"Pinky destination: {self.destination}")

    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """Pinky aims 4 tiles ahead of wherever pacman is facing"""
        # pacman_dir[1] contains either 1 or -1
        dist = pacman_dir[1] * TILE_SIZE * 4

        # editing the x coordinate
        if pacman_dir[0] == "x":

            if 0 < pacman_dir[1] + dist < 477:
                target = (pacman_pos[0] + dist, pacman_pos[1])
            else:
                return pacman_pos

        else:

            if 0 < pacman_dir[1] + dist < 558:
                target = (pacman_pos[0], pacman_pos[1] + dist)

            else:
                return pacman_pos

        return target

        # editing the y coordinate
