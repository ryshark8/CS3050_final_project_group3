"""Orange ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost
from config import TILE_SIZE, DEBUG, IMAGE_DIR


class Clyde(Ghost):
    """class for orange ghost"""

    JAIL_TIME = 12
    RESET_JAIL_TIME = 6

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=IMAGE_DIR / "ghosts" / "clyde",
            level_corners=level_corners,
        )

        self.center_x = self.jail_center[0] + self.width * 2
        self.center_y = self.jail_center[1]
        self.jail_time = self.JAIL_TIME

        self.destination = [self.center_x, self.jail_center[1] - self.height]
        self.assigned_corner = "bottom_left"

    def reset(self):
        """sends Clyde back to jail during respawn"""
        self.center_x = self.jail_center[0] + self.width + 15
        self.center_y = self.jail_center[1]

        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] - self.height]
        self.move_timer = 0
        self.path = None
        self.jailed = True

    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """
        Clyde tracks pacman exactly, but goes back towards
        assigned corner when he gets too close
        """
        if self.__pacman_nearby(pacman_pos):

            if DEBUG:
                print("PACMAN NEAR")
            return self.get_random_coordinate(self.assigned_corner)

        return pacman_pos

    def __pacman_nearby(self, pacman_pos):
        """
        returns True if pacman within 8 tiles in both directions, otherwise False
        """
        ghost_x, ghost_y = self.position
        pacman_x, pacman_y = pacman_pos

        boundary = 8 * TILE_SIZE

        if DEBUG:
            print(f"boundary: {boundary}")
            print(f"x_difference: {abs(ghost_x - pacman_x)}")
            print(f"y_difference: {abs(ghost_y - pacman_y)}")

            print(f"result: {abs(ghost_x - pacman_x) <= boundary and
                abs(ghost_y - pacman_y) <= boundary}")

        return (
            abs(ghost_x - pacman_x) <= boundary and abs(ghost_y - pacman_y) <= boundary
        )
