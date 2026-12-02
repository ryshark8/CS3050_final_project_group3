"""Basic ghost functionality"""

import random
from pathlib import Path
from enum import Enum
from collections import deque
import arcade
from config import TILE_SIZE, DEBUG, BOARD_HEIGHT, BOARD_WIDTH


class Ghost(arcade.Sprite):
    """
    Parent class for each individual ghost sprite
    """

    FRAME_DURATION = 0.5
    CHASE_TIME_ITER = 4  # time between path recalculations when chasing pacman
    CHASE_TIME_TOTAL = 10
    SCATTER = [2, 2, 4, 4]
    SCARED_TIME = 6
    SPEED = 2
    POINT_VALUE = 200

    class Mode(Enum):
        """Defining different movement patterns"""

        JAIL = "jail"
        CHASE = "chase"
        SCATTER = "scatter"
        SCARED = "scared"
        EATEN = "eaten"

    group_mode = Mode.SCATTER

    REPATH_COOLDOWN = 0.25

    REPATH_COOLDOWN = 0.25

    """
    Mode represents state of the ghosts in the game which are triggered by different events.
    Each mode has an associated movement pattern and/or texture
    """

    def __init__(self, jail_center, sprite_files, level_corners):

        super().__init__()

        frames = [arcade.load_texture(str(frame)) for frame in sprite_files.iterdir()]
        scared_frames = [
            arcade.load_texture(str(frame))
            for frame in Path("images/ghosts/scared").iterdir()
        ]
        eye_frames = [
            arcade.load_texture(str(frame))
            for frame in Path("images/ghosts/eyes").iterdir()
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

        self.textures = self.frames["down"]
        self.texture = self.textures[0]
        self.size = (TILE_SIZE * 2, TILE_SIZE * 2)

        self.barrier_list = None
        self._blocked = None  # caching a set of cells that are blocked

        self.elapsed_time = 0
        self.animation_timer = 0
        self.move_timer = 0
        self.speed = self.SPEED

        self.repath_cooldown = 0

        # for jail functionality
        self.jail_time = None
        self.jail_center = jail_center

        self.mode = self.Mode.JAIL

        self.destination = None
        self.path = None
        self.path_index = 0
        self.assigned_corner = None
        self.recalculate = True
        self.timer = 0
        self.chase_scatter_iters = 0
        self.point_value = self.POINT_VALUE
        self.new_path = True

        self.level_corners = level_corners

    def update(self, delta_time, pacman_pos, pacman_corner):
        """
        updating ghost position and animation
        """
        # movement logic
        match self.mode.value:

            case "jail":

                if self.move_timer >= self.jail_time:
                    self.mode = self.group_mode

                direction = self.jail(pacman_pos)
                animation = self.classic_animation

            case "chase":
                direction = self.chase(pacman_pos)
                animation = self.classic_animation

            case "scatter":
                direction = self.scatter()
                animation = self.classic_animation

            case "eaten":
                direction = self.eaten()
                self.eaten_animation(direction=direction)
                return

            case "scared":
                if self.move_timer >= self.SCARED_TIME:
                    self.mode = self.group_mode
                    self.speed = self.SPEED
                direction = self.scared(pacman_corner)
                animation = self.scared_animation

        # update the animation
        # TODO: add condition for if direction has changed
        if self.animation_timer >= self.FRAME_DURATION:
            animation(direction=direction)
            self.animation_timer = 0

        self.move_timer += delta_time
        self.elapsed_time += delta_time
        self.animation_timer += delta_time
        self.repath_cooldown -= delta_time

    def jail(self, pacman_pos):
        """
        dictates movement for when ghosts are in jail
        """
        if self.center_y == self.destination[1]:
            # go down
            if self.center_y > self.jail_center[1]:
                self.destination[1] = self.jail_center[1] - self.height

            else:
                self.destination[1] = self.jail_center[1] + self.height

        distance = self.destination[1] - self.center_y
        speed = min(self.speed, abs(distance))
        sign = (distance > 0) - (distance < 0)
        self.center_y += speed * sign

        # to help avoid not having a path once chasing starts
        if self.path is None and self.elapsed_time >= self.jail_time // 2:
            self.path = arcade.astar_calculate_path(
                start_point=self.position,
                end_point=pacman_pos,
                astar_barrier_list=self.barrier_list,
                diagonal_movement=False,
            )

        return ("y", distance)

    # def chase(self, pacman_pos):
    #     """basic chasing movement"""
    #     recalculate = self.destination is None or tuple(self.position) == tuple(
    #         self.destination
    #     )

    #     if recalculate:
    #         target = (
    #             round(pacman_pos[0] / TILE_SIZE) * TILE_SIZE,
    #             round(pacman_pos[1] / TILE_SIZE) * TILE_SIZE,
    #         )

    #         path = arcade.astar_calculate_path(
    #             start_point=self.position,
    #             end_point=target,  # make the target NOT pacmans position
    #             astar_barrier_list=self.barrier_list,
    #             diagonal_movement=False,
    #         )

    #         if path:
    #             self.path = path
    #             # TODO: change this logic so that it goes to more than just the
    #             # first position of the path
    #             standing = tuple(path[0]) == tuple(self.position)
    #             self.destination = path[1] if standing and len(path) > 1 else path[0]

    #     return self.move()

    # ------------- path finding helpers  --------------------

    def blocked_cells(self):
        """checks is cell is blocked"""
        if self._blocked is None:
            self._blocked = set(self.barrier_list.barrier_list)
        return self._blocked

    def in_bounds(self, cell):
        """Wether a cell is in bounds or in the barrier list"""
        bl = self.barrier_list
        return bl.left <= cell[0] <= bl.right and bl.bottom <= cell[1] <= bl.top

    def snap_to_open_cell(self, pos, max_radius=2):
        """
        return the nearest cell in grid units that is not a wall
        or None, have to do this to stop the jitter that was happening when A*
        failed
        """
        gs = self.barrier_list.grid_size
        blocked = self.blocked_cells()

        cx, cy = round(pos[0] / gs), round(pos[1] / gs)
        best, best_dist = None, float("inf")
        for dx in range(-max_radius, max_radius + 1):
            for dy in range(-max_radius, max_radius + 1):
                cell = (cx + dx, cy + dy)
                if cell in blocked or not self.in_bounds(cell):
                    continue
                dist = abs(cell[0] * gs - pos[0]) + abs(cell[1] * gs - pos[1])
                if dist < best_dist:
                    best, best_dist = cell, dist
        return best

    def find_path(self, start_pos, end_pos):
        """
        I have just done BFS for a video game :/
        """
        gs = self.barrier_list.grid_size

        start = self.snap_to_open_cell(start_pos)
        if start is None:
            return None

        # CHANGED: the raw target cell, used for "closest reachable cell"
        # if the snapped target is missing or unreachable
        target = (round(end_pos[0] / gs), round(end_pos[1] / gs))
        end = self.snap_to_open_cell(end_pos)

        blocked = self.blocked_cells()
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
                if nxt in came_from or nxt in blocked or not self.in_bounds(nxt):
                    continue
                came_from[nxt] = current
                queue.append(nxt)

        # Fall back to the closest reachable cell.
        if end is None or end not in came_from:
            end = closest

        path = []
        cell = end
        while cell is not None:
            path.append((cell[0] * gs, cell[1] * gs))
            cell = came_from[cell]
        path.reverse()
        return path

    def set_path(self, path):
        """start following the new path"""
        self.path = path
        self.path_index = 0
        self.destination = path[0]

    def follow_path(self):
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

    def can_repath(self):
        """
        True if this ghost is allowed to run find_path this frame
        doing this because I was calling it too often, making the
        frames slow down a ton
        """
        return self.new_path and self.repath_cooldown <= 0

    # # ------------- movement -------------------

    def chase(self, pacman_pos):
        # check to see if we need new path
        if self.can_repath():
            self.repath_cooldown = self.REPATH_COOLDOWN
            path = self.find_path(self.position, pacman_pos)

            # if find_path returns None keep the old path
            # and continure to follow it
            if path:
                self.set_path(path)

            self.new_path = False

        direction = self.follow_path()

        # if self.move_timer >= self.CHASE_TIME_ITER:
        #     self.move_timer = 0
        #     self.new_path = True

        return direction

    def can_repath(self):
        """
        True if this ghost is allowed to run find_path this frame
        doing this because I was calling it too often, making the
        frames slow down a ton
        """
        return self.new_path and self.repath_cooldown <= 0

    # ------------- movement -------------------

    # def chase(self, pacman_pos):
    #     # check to see if we need new path
    #     if self.can_repath():
    #         self.repath_cooldown = self.REPATH_COOLDOWN
    #         path = self.find_path(self.position, pacman_pos)

    #         # if find_path returns None keep the old path
    #         # and continure to follow it
    #         if path:
    #             self.set_path(path)

    #         self.new_path = False

    #     direction = self.follow_path()

    #     if self.move_timer >= self.CHASE_TIME_ITER:
    #         self.move_timer = 0
    #         self.new_path = True

    #     return direction

    def scatter(self):
        """
        "scatter mode" i.e when ghosts are returning to
        their own corners briefly in between chase sessions
        """
        #conditions for recalculation
        has_scatter_path = self.path is not None and self.path[-1] == self.level_corners[self.assigned_corner]

        #TODO make more random
        if self.can_repath() and not has_scatter_path:
            self.repath_cooldown = self.REPATH_COOLDOWN
            target = self.level_corners[self.assigned_corner]
            path = self.find_path(self.position, target)

            if path:
                self.set_path(path)

            self.new_path = False

        direction = self.follow_path()

        return direction
    
    # def scatter(self):
    #     """
    #     "scatter mode" i.e when ghosts are returning to
    #     their own corners briefly in between chase sessions
    #     """

    #     # conditions for recalculation

    #     has_scatter_path = (
    #         self.path is not None
    #         and self.path[-1] == self.level_corners[self.assigned_corner]
    #     )

    #     recalculate = not has_scatter_path or self.at_final_destination()

    #     if recalculate:

    #         target = self.level_corners[self.assigned_corner]

    #         path = arcade.astar_calculate_path(
    #             start_point=self.position,
    #             end_point=target,
    #             astar_barrier_list=self.barrier_list,
    #             diagonal_movement=False,
    #         )

    #         if path:
    #             self.path = path
    #             self.path_index = 0

    #     self.destination = self.path[self.path_index]

    #     return self.move()

    def scared(self, pacman_corner):
        if self.can_repath():
            self.repath_cooldown = self.REPATH_COOLDOWN
            dest_corner = self.get_opposite_corner(pacman_corner)

            #we want to run away from pacman, so go somewhere in the opposite corner
            dest_corner = self.get_opposite_corner(pacman_corner)
            x, y = self.get_random_coordinate(dest_corner)
            
            path = self.find_path(self.position, (x, y))

            if path:
                if DEBUG:
                    print("setting new scared path")
                self.set_path(path)
                self.new_path = False
            # else here would be when it is in a wall

            self.chase_timer = 0

        direction = self.follow_path()

        # # check if we should go back to chasing yet
        # if self.move_timer >= self.SCATTER[1]:
        #     self.mode = self.Mode.CHASE
        #     self.move_timer = 0
        #     self.new_path = True

        return direction

    # def scared(self, pacman_corner):
    #     """movement for scared ghosts"""
    #     recalculate = self.destination is None or tuple(self.position) == tuple(
    #         self.destination
    #     )

    #     if recalculate:
    #         # find the opposite of pacmans coordinates
    #         # take pacman's coordinates and flip them?? ->
    #         # use AStar calculation o find the path to get there

    #         target = self.get_opposite_corner(pacman_corner)

    #         path = arcade.astar_calculate_path(
    #             start_point=self.position,
    #             end_point=target,
    #             astar_barrier_list=self.barrier_list,
    #             diagonal_movement=False,
    #         )

    #         if path:
    #             standing = tuple(path[0]) == tuple(
    #                 self.position
    #             )  # first line in the path is ghost's current position
    #             self.destination = path[1] if standing and len(path) > 1 else path[0]

    #     return self.move()

    def eaten(self):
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
            self.sync_with_group()
            self.speed = self.SPEED
            return self.move()

        if not has_jail_path:

            target = self.level_corners[self.assigned_corner]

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
        if self.mode is not self.Mode.SCARED and self.mode is not self.Mode.JAIL:
            self.mode = self.Mode.SCARED
            self.move_timer = 0
            self.speed *= 0.75
        return

    def make_eaten(self):
        """allows game logic to put ghost in eaten mode when there is a collision"""
        if self.mode is not self.Mode.EATEN:
            self.mode = self.Mode.EATEN
            self.move_timer = 0
            self.point_value *= 2
            self.speed *= 1.25

    def at_final_destination(self):
        """
        helper function to see if the ghost should move to the next path index & if path should be recalculated.
        returns True if a new path needs to be recalculated, otherwise returns false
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

    """
    animation helper functions
    """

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
    def scared_animation(self, direction):
        """animation for when ghosts are in scared mode"""

        # extracing deciaml from the move time (if move timer @ 4.5, decimal will be 0.5)
        decimal = self.move_timer % 1

        # ghost should be white three times a second
        white_timing = (
            (decimal <= 0.16) or (0.34 <= decimal <= 0.51) or (0.68 <= decimal <= 0.85)
        )

        # ghosts only blink when time is halfway up
        white_ghost = self.move_timer > self.SCARED_TIME // 2 and white_timing

        if white_ghost:
            self.textures = self.frames["white"]

        else:
            self.textures = self.frames["blue"]

        self.update_texture_index()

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

        return

    def update_texture_index(self):
        """helper fucntion to keep animation functions clean"""
        self.cur_texture_index = (self.cur_texture_index + 1) % len(self.textures)
        self.texture = self.textures[self.cur_texture_index]

    def sync_with_group(self):
        """when ghost reaches jail after being eaten, movement pattern must sync with the timer in game_logic"""
        self.mode = self.group_mode

    """for resetting the game, will be overwritting in child classes"""

    def reset(self):
        pass

    def get_random_coordinate(self, corner):

        corner_x, corner_y = self.level_corners[corner][0], self.level_corners[corner][1]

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