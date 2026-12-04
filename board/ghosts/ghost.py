"""Basic ghost functionality"""

import random
from pathlib import Path
from enum import Enum
from collections import deque
import arcade
from config import TILE_SIZE, DEBUG, BOARD_HEIGHT, BOARD_WIDTH, IMAGE_DIR


class Ghost(arcade.Sprite):
    """
    Parent class for each individual ghost sprite
    """

    FRAME_DURATION = 0.5
    CHASE_TIME_TOTAL = 10
    SCATTER = [7, 7, 5, 5]
    SCARED_TIME = 6
    SPEED = 2
    INTIAL_POINT_VALUE = 200

    class Mode(Enum):
        """Defining different movement patterns"""

        CHASE = "chase"
        SCATTER = "scatter"
        SCARED = "scared"
        EATEN = "eaten"

    group_mode = Mode.SCATTER

    REPATH_COOLDOWN = 0.25

    """
    Mode represents state of the ghosts in the game which are triggered by different events.
    Each mode has an associated movement pattern and/or texture
    """

    def __init__(self, jail_center, sprite_files, level_corners):

        super().__init__()

        frames = [
            arcade.load_texture(str(frame)) for frame in sorted(sprite_files.iterdir())
        ]
        scared_frames = [
            arcade.load_texture(str(frame))
            for frame in sorted((IMAGE_DIR / "ghosts" / "scared").iterdir())
        ]
        eye_frames = [
            arcade.load_texture(str(frame))
            for frame in sorted((IMAGE_DIR / "ghosts" / "eyes").iterdir())
        ]

        self.frames = {
            "down": frames[:2],
            "left": frames[2:4],
            "right": frames[4:6],
            "up": frames[6:8],
            "blue": scared_frames[:2],
            "white": scared_frames[2:],
            "eyes_down": eye_frames[0],
            "eyes_left": eye_frames[1],
            "eyes_right": eye_frames[2],
            "eyes_up": eye_frames[3],
        }

        # ghost appearance
        self.textures = self.frames["down"]
        self.texture = self.textures[0]
        self.size = (TILE_SIZE * 2, TILE_SIZE * 2)

        # pathfinding
        self.barrier_list = None
        self._blocked = None  # caching a set of cells that are blocked
        self.repath_cooldown = 0
        self.destination = None
        self.path = None
        self.path_index = 0
        self.assigned_corner = None
        self.new_path = True

        # timers
        self.elapsed_time = 0
        self.animation_timer = 0
        self.move_timer = 0

        self.speed = self.SPEED

        # for jail functionality
        self.jail_time = None
        self.jail_center = jail_center
        self.mode = self.Mode.SCATTER
        self.jailed = True

        self.prev_movement = None
        self.dir_change = False

        self.level_corners = level_corners
        self.point_value = self.INTIAL_POINT_VALUE

    def update(self, delta_time, pacman_pos, pacman_corner, pacman_dir, scared_timer):
        """
        updating ghost position and animation
        """
        # movement logic
        match self.mode.value:

            case "chase":
                direction, animation = self.chase(pacman_pos, pacman_corner, pacman_dir)

            case "scatter":
                direction, animation = self.scatter(pacman_pos)

            case "eaten":
                self.eaten()
                # animation and direction are not handled by timers
                return

            case "scared":
                direction, animation = self.scared(pacman_pos, pacman_corner)

        # update the animation
        self.animate(animation, direction, scared_timer)

        self.prev_movement = direction
        self.move_timer += delta_time
        self.elapsed_time += delta_time
        self.animation_timer += delta_time
        self.repath_cooldown -= delta_time

        # rejoin chase/scatter once out of jail
        if self.jailed and self.move_timer >= self.jail_time:
            self.mode = self.group_mode
            self.jailed = False

    def animate(self, animation, direction, scared_timer):
        """controls the different animations"""
        # scared ghosts require different animation to sync
        if self.mode is not self.Mode.SCARED:

            if self.animation_timer >= self.FRAME_DURATION or self.__direction_change(
                direction
            ):
                animation(direction=direction)
                self.animation_timer = 0

        else:

            # scared animation handles frames seperately
            animation(scared_timer)

    def chase(self, pacman_pos, pacman_corner, pacman_dir):
        """handles chasing movement and animation"""
        if self.jailed:
            direction = self.__jail_movement(pacman_pos)

        else:
            direction = self.__chase_movement(pacman_pos, pacman_corner, pacman_dir)

        animation = self.classic_animation
        return direction, animation

    def scatter(self, pacman_pos):
        """handles scatter movement and animation"""
        if self.jailed:
            direction = self.__jail_movement(pacman_pos)

        else:
            direction = self.__scatter_movement()
        animation = self.classic_animation

        return direction, animation

    def scared(self, pacman_pos, pacman_corner):
        """handles scared movement and animation"""
        # once the 5 seconds are up, return to normal movement
        if self.move_timer >= self.SCARED_TIME:
            self.mode = self.group_mode

        # if ghosts are still in jail, they can't leave but their
        # animation must change
        if self.jailed is True:
            direction = self.__jail_movement(pacman_pos)

        else:
            direction = self.__scared_movement(pacman_corner)

        animation = self.scared_animation
        return direction, animation

    def eaten(self):
        """handles eaten movement and animations"""
        direction = self.__eaten_movement()
        self.eaten_animation(direction=direction)

    def __jail_movement(self, pacman_pos):
        """
        dictates movement for when ghosts are in jail
        """
        if self.center_y == self.destination[1]:
            # go down
            if self.center_y > self.jail_center[1]:
                self.destination = (
                    self.destination[0],
                    self.jail_center[1] - self.height,
                )

            else:
                self.destination = (
                    self.destination[0],
                    self.jail_center[1] + self.height,
                )

        distance = self.destination[1] - self.center_y
        speed = min(self.speed, abs(distance))
        sign = (distance > 0) - (distance < 0)
        self.center_y += speed * sign

        # to help avoid not having a path once chasing starts
        if self.path is None and self.elapsed_time >= self.jail_time // 2:
            path = self.__find_path(self.position, pacman_pos)

            # if find_path returns None keep the old path
            # and continure to follow it
            if path:
                self.__set_path(path)

        return ("y", distance)

    # ------------- path finding helpers  --------------------

    def __blocked_cells(self):
        """checks is cell is blocked"""
        if self._blocked is None:
            self._blocked = set(self.barrier_list.barrier_list)
        return self._blocked

    def __in_bounds(self, cell):
        """Wether a cell is in bounds or in the barrier list"""
        bl = self.barrier_list
        return bl.left <= cell[0] <= bl.right and bl.bottom <= cell[1] <= bl.top

    def __snap_to_open_cell(self, pos, max_radius=2):
        """
        return the nearest cell in grid units that is not a wall
        or None, have to do this to stop the jitter that was happening when A*
        failed
        """
        gs = self.barrier_list.grid_size
        blocked = self.__blocked_cells()

        cx, cy = round(pos[0] / gs), round(pos[1] / gs)
        best, best_dist = None, float("inf")
        for dx in range(-max_radius, max_radius + 1):
            for dy in range(-max_radius, max_radius + 1):
                cell = (cx + dx, cy + dy)
                if cell in blocked or not self.__in_bounds(cell):
                    continue
                dist = abs(cell[0] * gs - pos[0]) + abs(cell[1] * gs - pos[1])
                if dist < best_dist:
                    best, best_dist = cell, dist
        return best

    def __find_path(self, start_pos, end_pos):
        """
        I have just done BFS for a video game :/
        """
        gs = self.barrier_list.grid_size

        start = self.__snap_to_open_cell(start_pos)
        if start is None:
            return None

        # if the snapped target is missing or unreachable
        target = (round(end_pos[0] / gs), round(end_pos[1] / gs))
        end = self.__snap_to_open_cell(end_pos)

        blocked = self.__blocked_cells()
        came_from = {start: None}
        queue = deque([start])

        # track the cell nearest the target as we go
        def dist_to_target(c):
            return abs(c[0] - target[0]) + abs(c[1] - target[1])

        closest = start
        closest_dist = dist_to_target(start)

        while queue:
            current = queue.popleft()
            if current == end:
                break

            d = dist_to_target(current)
            if d < closest_dist:
                closest, closest_dist = current, d

            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (current[0] + dx, current[1] + dy)
                if nxt in came_from or nxt in blocked or not self.__in_bounds(nxt):
                    continue
                came_from[nxt] = current
                queue.append(nxt)

        # go back to the closest reachable cell
        if end is None or end not in came_from:
            end = closest

        path = []
        cell = end
        while cell is not None:
            path.append((cell[0] * gs, cell[1] * gs))
            cell = came_from[cell]
        path.reverse()
        return path

    def __set_path(self, path):
        """start following the new path"""
        self.path = path
        self.path_index = 0
        if not self.jailed:
            self.destination = path[0]

    def __follow_path(self):
        """Move on the current path"""
        if self.path is None:
            return ("x", 0)

        if self.position == self.destination:
            if self.path_index < len(self.path) - 1:
                self.path_index += 1
                self.destination = self.path[self.path_index]
            else:
                self.new_path = True

        return self.move()

    def __can_repath(self):
        """
        True if this ghost is allowed to run find_path this frame
        doing this because I was calling it too often, making the
        frames slow down a ton
        """
        return (self.new_path and self.repath_cooldown <= 0) or self.path is None

    # # ------------- movement -------------------

    def __chase_movement(self, pacman_pos, pacman_corner, pacman_dir):
        """
        movement for when the ghosts are in chase mode
        """
        # check to see if we need new path
        if self.__can_repath():
            self.repath_cooldown = self.REPATH_COOLDOWN
            target = self.get_chase_target(
                pacman_pos=pacman_pos,
                pacman_corner=pacman_corner,
                pacman_dir=pacman_dir,
            )

            if DEBUG:
                print(f"target: {target}")
            path = self.__find_path(self.position, target)

            # if find_path returns None keep the old path
            # and continure to follow it
            if path:
                self.__set_path(path)

            self.new_path = False

        direction = self.__follow_path()

        return direction

    # ------------- movement -------------------

    def __scatter_movement(self):
        """
        "scatter mode" i.e when ghosts are returning to
        their own corners briefly in between chase sessions
        """
        # conditions for recalculation
        has_scatter_path = (
            self.path is not None
            and self.path[-1] == self.level_corners[self.assigned_corner]
        )

        if self.__can_repath() and not has_scatter_path:
            self.repath_cooldown = self.REPATH_COOLDOWN
            target = self.get_random_coordinate(self.assigned_corner)
            path = self.__find_path(self.position, target)

            if path:
                self.__set_path(path)

            self.new_path = False

        direction = self.__follow_path()

        return direction

    def __scared_movement(self, pacman_corner):
        """
        movement pattern for ghosts in scared mode
        """
        if self.__can_repath():
            self.repath_cooldown = self.REPATH_COOLDOWN
            dest_corner = self.get_opposite_corner(pacman_corner)

            # we want to run away from pacman, so go somewhere in the opposite corner
            dest_corner = self.get_opposite_corner(pacman_corner)
            x, y = self.get_random_coordinate(dest_corner)

            path = self.__find_path(self.position, (x, y))

            if path:
                if DEBUG:
                    print("setting new scared path")
                self.__set_path(path)
                self.new_path = False
            # else here would be when it is in a wall

        return self.__follow_path()

    def __eaten_movement(self):
        """movement for eaten ghosts"""

        # recalcualte if there is not currently a valid path to jail
        has_jail_path = self.path is not None and tuple(self.path[-1]) == tuple(
            self.jail_center
        )

        # check to see if we've reached jail center
        # (using has_jail_path for confirmation that we haven't
        # reached a different final dest)
        reached_jail = has_jail_path and self.at_final_destination()

        if reached_jail:
            # ghosts coming out of jail will go into chase mode
            # and sync with group once game_logic timer is up
            self.mode = self.Mode.CHASE
            self.speed = self.SPEED
            return self.move()

        if not has_jail_path:

            path = arcade.astar_calculate_path(
                start_point=tuple(self.position),
                end_point=tuple(self.jail_center),
                astar_barrier_list=self.barrier_list,
                diagonal_movement=False,
            )

            if path:
                self.path = path
                self.path_index = 0

        self.destination = self.path[self.path_index]
        return self.move()

    def move(self):
        """General orthogonal movement function"""

        direction = ("x", 0)
        if self.destination is not None:

            x_diff = self.destination[0] - self.center_x
            y_diff = self.destination[1] - self.center_y

            # can only move orthogonally
            if x_diff:
                speed = min(self.speed, abs(x_diff))
                sign = (x_diff > 0) - (x_diff < 0)
                self.center_x += speed * sign
                direction = ("x", x_diff)

            elif y_diff:
                speed = min(self.speed, abs(y_diff))
                sign = (y_diff > 0) - (y_diff < 0)
                self.center_y += speed * sign
                direction = ("y", y_diff)

        return direction

    def get_opposite_corner(self, corner):
        """helper function for scared movement"""

        if corner == "bottom_left":
            opposite = "top_right"

        elif corner == "bottom_right":
            opposite = "top_left"

        elif corner == "top_left":
            opposite = "bottom_right"

        else:
            opposite = "bottom_left"

        if DEBUG:
            print(f"pacman: {corner}")
            print(f"opposite: {opposite}")

        return opposite

    def make_scared(self):
        """allows game_logic to alter mode of ghosts for certain events"""
        if DEBUG:
            print("SCARING...")
        if self.mode is not self.Mode.SCARED:
            self.mode = self.Mode.SCARED
            self.speed *= 0.75

        # move_timer should be set to 0 unless ghost in jail
        #  because a second megadot extends time
        if not self.jailed:
            self.move_timer = 0

    def make_eaten(self):
        """allows game logic to put ghost in eaten mode when there is a collision"""
        if self.mode is not self.Mode.EATEN:
            self.mode = self.Mode.EATEN
            self.move_timer = 0
            self.point_value = self.INTIAL_POINT_VALUE
            self.speed *= 1.5

    def at_final_destination(self):
        """
        helper function to see if the ghost should move to the next path index &
        if path should be recalculated. returns True if a new path needs to be
        recalculated, otherwise returns false
        """

        # conditions for recalculation
        destination_reached = tuple(self.destination) == tuple(self.position)
        end_of_path = tuple(self.destination) == tuple(self.path[-1])

        if destination_reached:

            if end_of_path:
                # go back an index
                self.path_index -= 1
                return True

            self.path_index += 1
            return False

        return False

    # ------- animation helper functions --------

    def classic_animation(self, direction):
        """animations for chase and scatter mode"""
        if direction[0] == "x":
            if direction[1] > 0:
                self.textures = self.frames["right"]
            else:
                self.textures = self.frames["left"]

        else:
            if direction[1] > 0:
                self.textures = self.frames["up"]
            else:
                self.textures = self.frames["down"]

        self.update_texture_index()

    # NOTE: direction only used for API consistency for update function
    def scared_animation(self, scared_timer):
        """animation for when ghosts are in scared mode"""

        # extracting decimal from the move time (if move timer @ 4.5, decimal will be 0.5)
        # ghost should be blinking
        white_timing = scared_timer % 1 <= 0.05

        # ghosts only blink when time is halfway up
        white_ghost = scared_timer > self.SCARED_TIME // 2 and white_timing

        if white_ghost:
            self.textures = self.frames["white"]

        else:
            self.textures = self.frames["blue"]

        if white_ghost or self.animation_timer >= self.FRAME_DURATION:
            self.update_texture_index()
            self.animation_timer = 0

    def eaten_animation(self, direction):
        """ghosts have been eaten animation"""
        if direction[0] == "x":
            if direction[1] > 0:
                self.texture = self.frames["eyes_right"]
            else:
                self.texture = self.frames["eyes_left"]

        else:
            if direction[1] > 0:
                self.texture = self.frames["eyes_up"]
            else:
                self.texture = self.frames["eyes_down"]

    def update_texture_index(self):
        """helper fucntion to keep animation functions clean"""
        self.cur_texture_index = (self.cur_texture_index + 1) % len(self.textures)
        self.texture = self.textures[self.cur_texture_index]

    def reset(self):
        """for resetting the game, will be overwritting in child classes"""

    def get_random_coordinate(self, corner):
        """
        returns a random coordinate withing a particular graph corner
        """
        corner_x, corner_y = (
            self.level_corners[corner][0],
            self.level_corners[corner][1],
        )

        if corner_x < BOARD_WIDTH // 2:
            x = random.randint(corner_x, BOARD_WIDTH // 2)

        else:
            x = random.randint(BOARD_WIDTH // 2, corner_x)

        if corner_y < BOARD_HEIGHT // 2:
            y = random.randint(corner_y, BOARD_HEIGHT // 2)

        else:
            y = random.randint(BOARD_HEIGHT // 2, corner_y)

        if DEBUG:
            print(corner_x, corner_y)
            print(x, y)
        return (x, y)

    def get_chase_target(self, pacman_pos, pacman_corner, pacman_dir):
        """unique for each child class"""

    def __direction_change(self, direction):

        if (
            self.prev_movement and direction[1] and self.prev_movement[1]
        ):  # must be nonzero  for this to work
            dir_prev = self.prev_movement[1] // abs(self.prev_movement[1])
            dir_curr = direction[1] // abs(direction[1])

            if direction[0] != self.prev_movement[0] or dir_curr != dir_prev:
                return True

        return False
