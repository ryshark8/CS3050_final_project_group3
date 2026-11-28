"""Basic ghost functionality"""

import random
from enum import Enum
import arcade
from config import TILE_SIZE, DEBUG, BOARD_WIDTH, BOARD_HEIGHT
from pathlib import Path



class Ghost(arcade.Sprite):
    """
    Parent class for each individual ghost sprite
    """

    FRAME_DURATION = 0.5
    CHASE_TIME_ITER = 4  # time between path recalculations when chasing pacman
    CHASE_TIME_TOTAL = 10
    SCATTER = [2, 2, 4, 4]
    SCARED_TIME = 5

    class Mode(Enum):
        """Defining different movement patterns"""
        JAIL = "jail"
        CHASE = "chase"
        SCATTER = "scatter"
        SCARED = "scared"
        EATEN = "eaten"
    
    group_mode = Mode.SCATTER

    """
    Mode represents state of the ghosts in the game which are triggered by different events.
    Each mode has an associated movement pattern and/or texture
    """

    

    def __init__(self, jail_center, sprite_files, level_corners):

        super().__init__()

        frames = [arcade.load_texture(str(frame)) for frame in sprite_files.iterdir()]
        scared_frames = [arcade.load_texture(str(frame)) for frame in Path("images/ghosts/scared").iterdir()]
    
        self.frames = {
            "down": frames[:2],
            "left": frames[2:4],
            "right": frames[4:6],
            "up": frames[6:8],
            "blue": scared_frames[:2],
            "white": scared_frames[2:]
        }

        self.textures = self.frames["down"]
        self.texture = self.textures[0]
        self.size = (TILE_SIZE * 2, TILE_SIZE * 2)

        self.barrier_list = None

        self.elapsed_time = 0
        self.animation_timer = 0
        self.move_timer = 0
        self.speed = 2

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

        self.level_corners = level_corners

    def update_animation(self, direction):
        """
        updating the ghost's animation
        """
        # make sure eyes are correct
        if self.mode is not self.Mode.SCARED:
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

        else:
            self.textures = self.frames["blue"]

        self.cur_texture_index = (self.cur_texture_index + 1) % len(self.textures)
        self.texture = self.textures[self.cur_texture_index]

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

            case "chase":
                direction = self.chase(pacman_pos)

            case "scatter":
                direction = self.scatter()

            case "eaten":
                pass
            case "scared":
                if self.move_timer >= self.SCARED_TIME:
                    self.mode = self.group_mode
                direction = self.scared(pacman_corner)

        # update the animation
        if self.animation_timer >= self.FRAME_DURATION:
            self.update_animation(direction=direction)
            self.animation_timer = 0

        self.move_timer += delta_time
        self.elapsed_time += delta_time
        self.animation_timer += delta_time

    def jail(self, pacman_pos):
        """
        dictates movement for when ghosts are in jail
        """
        if self.center_y == self.destination[1]:
            # go down
            if self.center_y > self.jail_center[1]:
                self.destination[1] = self.jail_center[1] - 6

            else:
                self.destination[1] = self.jail_center[1] + 6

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

    def chase(self, pacman_pos):
        recalculate = self.destination is None or tuple(self.position) == tuple(self.destination)

        if recalculate:
            target = (round(pacman_pos[0] / TILE_SIZE) * TILE_SIZE,
                      round(pacman_pos[1] / TILE_SIZE) * TILE_SIZE)

            path = arcade.astar_calculate_path(
                start_point=self.position,
                end_point=target,   # make the target NOT pacmans position
                astar_barrier_list=self.barrier_list,
                diagonal_movement=False,
            )
            
            if path:
                self.path = path
                #TODO: change this logic so that it goes to more than just the first position of the path
                standing = tuple(path[0]) == tuple(self.position)
                self.destination = path[1] if standing and len(path) > 1 else path[0]

        return self.move()

    def scatter(self):
        """
        function that dictates movement for "scatter mode" i.e when ghosts are returning to
        their own corners briefly in between chase sessions
        """

        #conditions for recalculation

        has_scatter_path = self.path is not None and self.path[-1] == self.level_corners[self.assigned_corner]

        recalculate = not has_scatter_path or self.at_destination()
        
        if recalculate:
            
            target = self.level_corners[self.assigned_corner]

            path = arcade.astar_calculate_path(
                start_point=self.position,
                end_point=target,
                astar_barrier_list=self.barrier_list,
                diagonal_movement=False,
            )

            if path:
                self.path = path
                self.path_index = 0
        
        self.destination = self.path[self.path_index]

        return self.move()

    def scared(self, pacman_corner):
        """movement for scared ghosts"""
        recalculate = self.destination is None or tuple(self.position) == tuple(self.destination)

        if recalculate:
            #find the opposite of pacmans coordinates
            #take pacman's coordinates and flip them?? -> use AStar calculation o find the path to get there
            
            target = self.get_opposite_corner(pacman_corner)

            path = arcade.astar_calculate_path(
                start_point=self.position,
                end_point=target,
                astar_barrier_list=self.barrier_list,
                diagonal_movement=False,
            )

            if path:
                standing = tuple(path[0]) == tuple(self.position) # first line in the path is ghost's current position
                self.destination = path[1] if standing and len(path) > 1 else path[0]

        return self.move()

    def eaten(self):
        """movement for eaten ghosts"""
        return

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

        if corner == "bottom_left": opposite = "top_right"

        elif corner == "bottom_right": opposite = "top_left"

        elif corner == "top_left": opposite = "bottom_right"

        else: opposite = "bottom_left"

        if DEBUG:
            print(f"pacman: {corner}")
            print(f"opposite: {opposite}")

        return self.level_corners[opposite]

    # def make_scatter(self):
    #     if DEBUG: print("SCATTERING...")
    #     if self.mode is not self.Mode.JAIL:
    #         self.mode = self.Mode.SCATTER

    #         if self.speed != 2:
    #             self.speed = 2

    #     Ghost.group_mode = self.Mode.SCATTER
    #     return

    # def make_chase(self):
    #     if DEBUG: print("CHASING...")
    #     if self.mode is not self.Mode.JAIL:
        
    #         self.mode = self.Mode.CHASE

    #         if self.speed != 2:
    #             self.speed = 2

    #     Ghost.group_mode = self.Mode.CHASE
    #     return

    def make_scared(self):
        if DEBUG: print("SCARING...")
        """allows game_logic to alter mode of ghosts for certain events"""
        if self.mode is not self.Mode.SCARED:
            self.mode = self.Mode.SCARED
            self.move_timer = 0

        return

    def back_to_jail(self):
        return


    def get_name():
        pass


    def at_destination(self):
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
                self.path_index -=1
                return True
                

            else:
                self.path_index += 1
                return False
        

        return False
        