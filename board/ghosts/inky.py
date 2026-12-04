"""Blue ghost"""

from pathlib import Path
from board.ghosts.ghost import Ghost
from config import DEBUG, IMAGE_DIR


class Inky(Ghost):
    """Class representing blue ghost"""

    JAIL_TIME = 4
    RESET_JAIL_TIME = 2

    def __init__(self, jail_center, level_corners):

        super().__init__(
            jail_center,
            sprite_files=IMAGE_DIR / "ghosts" / "inky",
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
        """
        sends Inky back to jail during respawn
        """

        self.center_x = self.jail_center[0] - (self.width + 15)
        self.center_y = self.jail_center[1]

        self.jail_time = self.RESET_JAIL_TIME
        self.destination = [self.center_x, self.jail_center[1] - self.height]
        self.move_timer = 0
        self.path = None
        self.jailed = True

        if DEBUG:
            print(f"Inky destination: {self.destination}")

    # there are probably a million better ways to do this but this is
    # what we're rocking with rn --sadie

    # NOTE: pacman_pos not used, just for API consistency
    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """Inky goes toward the corner of the board that pacman is moving toward"""
        match pacman_corner:

            case "top_left":
                if pacman_dir == ("x", 1):
                    dest = "top_right"
                elif pacman_dir == ("y", -1):
                    dest = "bottom_left"
                else:
                    dest = pacman_corner
            case "top_right":
                if pacman_dir == ("x", -1):
                    dest = "top_left"
                elif pacman_dir == ("y", -1):
                    dest = "bottom_left"
                else:
                    dest = pacman_corner

            case "bottom_left":
                if pacman_dir == ("y", 1):
                    dest = "top_left"
                elif pacman_dir == ("x", 1):
                    dest = "bottom_right"
                else:
                    dest = pacman_corner

            case "bottom_right":
                if pacman_dir == ("y", 1):
                    dest = "top_right"
                elif pacman_dir == ("x", -1):
                    dest = "bottom_left"
                else:
                    dest = pacman_corner

        return self.get_random_coordinate(dest)
