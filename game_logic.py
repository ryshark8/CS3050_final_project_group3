"""
game_logic brings together all the pieces on the board, and the interactions
they have with each other
"""

# some module imports
import arcade

# some file imports
from board import pacman_board
from board.levels.level import Level
from board.levels import level1_board, level2_board, level3_board
from board.dots_and_fruits.fruits import Fruit, fruit_for_level
from board.ghosts.blinky import Blinky
from board.ghosts.pinky import Pinky
from board.ghosts.inky import Inky
from board.ghosts.clyde import Clyde
from board.ghosts.ghost import Ghost
from board.screens import StartView, GameOverView
from board.popup import Popup

from pacman import Pacman

from config import (
    TILE_SIZE,
    DEBUG,
    SOUND_DIR,
    FOOTER_HEIGHT,
    LIFE_ICON_SIZE,
    LIFE_ICON_GAP,
    MARGIN,
)


class GameState:
    """Initialize game state variables"""

    def __init__(self):
        self.levels = [
            Level(level1_board.maze, "level One"),
            Level(level2_board.maze, "Level Two"),
            Level(level3_board.maze, "Level Three"),
        ]
        self.current_level = 0
        self.current_score = 0
        self.dots_eaten = 0
        self.mega_dots_eaten = 0

    def initialize_level(self):
        """Intitialize the level variables"""
        # score is intentionally NOT reset here so it carries over between levels
        self.dots_eaten = 0
        self.mega_dots_eaten = 0

    def add_score(self, points):
        """Increment the score variable"""
        self.current_score += points

    def advance_level(self):
        """Increment level number if last one not yet reached"""
        if self.current_level < len(self.levels) - 1:
            self.current_level += 1


class GamePhysics:
    """Initialize game physics"""
    def __init__(self):
        self.pacman_walls = None
        self.pacman_engine = None
        self.ghost_engines = []
        self.barrier_list = None

    def pacman_physics(self, pacman, wall_list, ghost_wall_list):
        """Control pacman physics"""

        self.pacman_walls = arcade.SpriteList(
            use_spatial_hash=True, spatial_hash_cell_size=32
        )

        self.pacman_walls.extend(wall_list)
        self.pacman_walls.extend(ghost_wall_list)

        pacman.walls = self.pacman_walls

        self.pacman_engine = arcade.PhysicsEngineSimple(pacman, self.pacman_walls)

    def update_pacman(self):
        """Update the pacman physics"""
        self.pacman_engine.update()


class GameObjects:
    """
    All the objects needed for the game
    """

    def __init__(self):
        """Initialize level specific objects"""
        self.fruit_list = None
        self.dot_list = None
        self.mega_dot_list = None
        self.num_dots = None

    def dot_count(self, board):
        """Track dots and mega dots"""
        self.dot_list = board.dot_list
        self.mega_dot_list = board.mega_dot_list
        self.num_dots = len(self.dot_list) + len(self.mega_dot_list)

    def spawn_fruit(self, current_level, position):
        """Spawn a fruit when the conditions have been met"""
        if len(self.fruit_list) == 0:  # only one at a time
            kind = fruit_for_level(current_level)
            self.fruit_list.append(Fruit(kind, *position))

            if DEBUG:
                print(f"Spawned: {kind}")


class GameView(arcade.View):
    """
    Main application class
    """

    def __init__(self):
        super().__init__()

        # Initial configurations
        self.background_color = (5, 5, 12)

        self.state = GameState()
        self.physics = GamePhysics()
        self.objects = GameObjects()
        self.username = ""

        self.board = None
        self.pacman = None
        self.ghost_list = None
        self.sprites = None

        self.next_fruit_index = 0

        # sounds
        self.chomp = arcade.load_sound(SOUND_DIR / "chomp.wav")
        self.death = arcade.load_sound(SOUND_DIR / "death.wav")
        self.eat_fruit = arcade.load_sound(SOUND_DIR / "eatfruit.wav")
        self.eat_ghost = arcade.load_sound(SOUND_DIR / "eatghost.wav")

        # popups / ghost mode timing (reset in setup)
        self.popups = []
        self.move_timer = 0
        self.group_mode = None
        self.scatter_index = 0
        self.scared_timer = 0
        self.paused_mode = None
        self.paused_time = 0

        # music / views
        self.theme = None
        self.theme_player = None
        self.start_view = None

        # use camera to shift the game up so we can see the footer
        self.camera = arcade.Camera2D()
        self.camera.bottom_left = (0, -FOOTER_HEIGHT)

        # little pac-men in the bottom
        self.life_icons = arcade.SpriteList()

    def setup(self):
        """set up the game view"""
        level = self.state.levels[self.state.current_level]

        self.board = pacman_board.PacmanBoard(level)

        # update high score on the new level
        self.board.update_high_score(self.state.current_score)

        self.state.initialize_level()

        # ---------- sprites --------------
        # Setup Pacman
        self.sprites = arcade.SpriteList()

        # Fruits
        self.objects.dot_list = arcade.SpriteList()
        self.objects.mega_dot_list = arcade.SpriteList()
        self.objects.fruit_list = arcade.SpriteList()

        self.state.dots_eaten = 0
        self.state.mega_dots_eaten = 0
        self.next_fruit_index = 0
        self.objects.dot_count(self.board)
        self.popups = []

        if DEBUG:
            print(level.rows, level.cols)

        self.create_pacman()
        self.create_ghosts(
            jail_center=level.find_jail_center(),
            level_corners=level.calculate_corners(),
            board_cols=level.cols,
            board_rows=level.rows,
        )

    def get_spawn_point(self):
        """Finds the open corridor just below the jail center"""
        jail_x, jail_y = self.board.level.find_jail_center()
        return jail_x, jail_y - 7 * TILE_SIZE

    def create_pacman(self):
        """
        calculated spawn coords to replace the hardcoded ones before
        turned this into a helper so I can use in fruits too
        """
        spawn_x, spawn_y = self.get_spawn_point()

        # carry lives over from the previous level
        old_pacman = self.pacman
        self.pacman = Pacman(spawn_x, spawn_y, self.board.level.board_width)
        if old_pacman is not None:
            self.pacman.lives = old_pacman.lives

        self.sprites.append(self.pacman)

        # call the physics engine for collisions
        self.physics.pacman_physics(
            self.pacman, self.board.wall_list, self.board.ghost_wall_list
        )

    def create_ghosts(self, jail_center, level_corners, board_rows, board_cols):
        """attributes needed for ghost movement later"""
        self.move_timer = 0
        self.group_mode = Ghost.Mode.SCATTER
        self.scatter_index = 0

        # intializing ghosts
        self.ghost_list = arcade.SpriteList()

        self.ghost_list.extend(
            [
                Blinky(jail_center, level_corners),
                Inky(jail_center, level_corners),
                Pinky(jail_center, level_corners),
                Clyde(jail_center, level_corners),
            ]
        )

        barrier_list = arcade.AStarBarrierList(
            moving_sprite=self.ghost_list[0],
            blocking_sprites=self.board.wall_list,
            grid_size=TILE_SIZE,
            left=0,
            right=board_cols * TILE_SIZE,
            bottom=0,
            top=board_rows * TILE_SIZE,
        )

        for ghost in self.ghost_list:
            ghost.barrier_list = barrier_list

    def reset(self):
        """Reset the game to the initial state."""
        self.setup()

    def update_life_icons(self):
        """Updates the life_icons list"""
        self.life_icons = arcade.SpriteList()
        for i in range(max(self.pacman.lives, 0)):
            icon = arcade.Sprite(self.pacman.open_texture)
            icon.scale = LIFE_ICON_SIZE / self.pacman.open_texture.width
            icon.center_x = MARGIN + i * (LIFE_ICON_SIZE + LIFE_ICON_GAP)
            icon.center_y = FOOTER_HEIGHT / 2
            self.life_icons.append(icon)

    def spawn_fruit(self):
        """spawns a fruit"""
        self.objects.spawn_fruit(self.state.current_level, self.get_spawn_point())

    def check_level_complete(self):
        """Moves game to next level once all dots have been eaten"""
        eaten = self.state.dots_eaten + self.state.mega_dots_eaten

        # Check if all dots have been eaten
        if eaten < self.objects.num_dots:
            return False

        # End game after final level is completed
        if self.state.current_level == len(self.state.levels) - 1:
            self.display_game_over(self.window, "game_won")

        else:
            self.state.advance_level()

            # Reset board for new level
            if self.state.current_level < len(self.state.levels):
                self.reset()

        return True

    def handle_ghost_collision(self, ghost_list):
        """handle what happens when ghost and pacman collide"""
        for ghost in ghost_list:
            if ghost:
                if ghost.mode is Ghost.Mode.SCARED:  # ghost is eaten
                    self.add_score(ghost.point_value, text=True)
                    ghost.make_eaten()
                    self.__increase__points()
                    if DEBUG:
                        print("EATEN")

                elif ghost.mode in (
                    Ghost.Mode.SCATTER,
                    Ghost.Mode.CHASE,
                ):  # pacman dies
                    if DEBUG:
                        print("Pacman hit a ghost, now he has to die.")
                    self.pacman.loose_life()
                    self.respawn_ghosts()
                    arcade.play_sound(self.death)

                else:  # if ghost in eaten mode, it doesn't matter if there is collision
                    pass

    def handle_dot_collision(self, hit_list):
        """Handle what happens when Pacman eats a dot"""
        for dot in hit_list:
            self.state.dots_eaten += 1
            self.add_score(10)
            dot.remove_from_sprite_lists()

            # play the sound effect!!!!
            arcade.play_sound(self.chomp)

            if DEBUG:
                print(
                    f"Score: {self.state.current_score}, "
                    f"Dots eaten: {self.state.dots_eaten}"
                )

            # (70, 160) here is the threshold for spawning fruits
            # so when you eat 70 one spawns and when you eat 157 one spawns
            # In the real game it is 170, but we do not have enough dots on the board
            # there are 157 dots on the board
            if self.state.dots_eaten in (70, 140):
                self.spawn_fruit()

    def handle_mega_dot_collision(self, hit_list):
        """"Handle what happens when Pacman eats a mega dot"""
        for mega_dot in hit_list:
            self.state.mega_dots_eaten += 1
            self.add_score(50)
            mega_dot.remove_from_sprite_lists()

            self.__scare__ghosts()
            # play the sound effect!!!!
            arcade.play_sound(self.chomp)

            if DEBUG:
                print(
                    f"Score: {self.state.current_score}, "
                    f"Mega Dots eaten: {self.state.mega_dots_eaten}"
                )

    def add_score(self, points, text=False):
        """Add points to the score board"""
        self.state.add_score(points)
        self.board.current_score_number.text = str(self.state.current_score)

        self.board.update_high_score(self.state.current_score)

        if text:
            if DEBUG:
                print("ADDING TEXT")
            self.popups.append(Popup(str(points), self.pacman.position))

    def get_pacman_corner(self, pacman_pos):
        """
        determines what quadrant of the board pacman is in
        """
        corner = ""
        board_center = (
            (self.board.cols * TILE_SIZE) / 2,
            (self.board.rows * TILE_SIZE) / 2,
        )
        if pacman_pos[0] > board_center[0]:
            corner = "top_right" if pacman_pos[1] > board_center[1] else "bottom_right"

        else:
            corner = "top_left" if pacman_pos[1] > board_center[1] else "bottom_left"

        return corner

    def update_game(self, delta_time):
        """updates the game"""

        # handle the ghost timing (i.e switching between states)
        pacman_corner = self.get_pacman_corner(self.pacman.position)
        pacman_dir = self.get_pacman_direction()
        self.ghost_list.update(
            delta_time=delta_time,
            pacman_pos=self.pacman.position,
            pacman_corner=pacman_corner,
            pacman_dir=pacman_dir,
            scared_timer=self.move_timer,  # used only when mode is scared
        )
        self.update_popups(delta_time)
        self.sprites.update(delta_time)
        self.physics.update_pacman()

        # Check collision after movement
        hit_ghosts = arcade.check_for_collision_with_list(self.pacman, self.ghost_list)

        if hit_ghosts:
            self.handle_ghost_collision(hit_ghosts)

        hit_dots = arcade.check_for_collision_with_list(
            self.pacman, self.objects.dot_list
        )

        if hit_dots:
            self.handle_dot_collision(hit_dots)

        hit_mega_dots = arcade.check_for_collision_with_list(
            self.pacman, self.objects.mega_dot_list
        )

        if hit_mega_dots:
            self.handle_mega_dot_collision(hit_mega_dots)

        # moves level forward if all dots eaten
        if (hit_dots or hit_mega_dots) and self.check_level_complete():
            return  # board was rebuilt

        self.objects.fruit_list.update(delta_time=delta_time)

        hit_fruits = arcade.check_for_collision_with_list(
            self.pacman, self.objects.fruit_list
        )

        for fruit in hit_fruits:
            self.add_score(fruit.points, text=True)
            arcade.play_sound(self.eat_fruit)
            fruit.remove_from_sprite_lists()

            if DEBUG:
                print(
                    f"Pacman ate a {fruit.kind} + {fruit.points} points\n"
                    f"Score: {self.state.current_score}, Dots eaten: {self.state.dots_eaten}"
                )

    def on_draw(self):
        """
        Render the screen.
        """
        self.clear()

        # draw game through the shifted camera
        self.camera.use()
        self.board.draw()
        self.ghost_list.draw()
        self.sprites.draw()
        self.objects.fruit_list.draw()

        for popup in self.popups:
            popup.draw()

        # footer
        self.window.default_camera.use()
        if len(self.life_icons) != max(self.pacman.lives, 0):
            self.update_life_icons()
        self.life_icons.draw()

    def on_update(self, delta_time):
        """
        Logic to update all parts of the game when necessary during gameplay
        """

        # ghosts toggle between CHASE and SCATTER as a group
        self.update_group_mode(delta_time)

        # When Pacman looses a life
        if self.pacman.is_dying:
            self.pacman.update_death(delta_time)

            if self.pacman.is_dead:  # death animation has finished
                self.pacman.kill_pacman()
                self.board.lives_remaining_number.text = str(self.pacman.lives)

                if self.pacman.lives <= 0:
                    self.display_game_over(self.window, "game_over")
                    if DEBUG:
                        print("GAME OVER")
            return  # freeze ghosts while dying

        self.update_game(delta_time)

    def on_key_press(self, symbol, modifiers):
        """
        Called whenever a key on the keyboard is pressed.
        """
        # block inputs while pacman is dying
        if self.pacman.is_dying:
            return
        # move pacman
        self.pacman.on_key_press(symbol, modifiers)

    def start_game(self, window, username):
        """Start a new game"""
        if getattr(self, "theme_player", None):
            arcade.stop_sound(self.theme_player)
            self.theme_player = None

        game = GameView()
        game.username = username
        game.setup()
        window.show_view(game)

    def display_start_screen(self, window):
        """Display the start screen"""
        self.theme = arcade.load_sound(SOUND_DIR / "theme.mp3")
        self.theme_player = arcade.play_sound(self.theme, loop=True)

        self.start_view = StartView(lambda username: self.start_game(window, username))
        window.show_view(self.start_view)

    def display_game_over(self, window, end_type):
        """Display the game over screen"""
        self.theme = arcade.load_sound("sounds/theme.mp3")
        self.theme_player = arcade.play_sound(self.theme, loop=True)
        game_over = GameOverView(
            lambda username: self.start_game(window, username),
            self.username,
            self.state.current_score,
            end_type
        )
        window.show_view(game_over)

    def update_group_mode(self, delta_time):
        """For universal ghost movement"""
        self.move_timer += delta_time

        # if we've gone through all four rounds of scatter, we now only chase
        permanent_chase = self.scatter_index == len(Ghost.SCATTER) - 1

        # currently in chase mode
        if self.group_mode == Ghost.Mode.CHASE:

            if self.move_timer >= Ghost.CHASE_TIME_TOTAL and not permanent_chase:

                self.group_mode = Ghost.Mode.SCATTER
                self.scatter_index += 1
                self.sync_ghosts()

        # or in scatter mode
        elif self.group_mode == Ghost.Mode.SCATTER:

            if self.move_timer >= Ghost.SCATTER[self.scatter_index]:
                self.group_mode = Ghost.Mode.CHASE
                self.sync_ghosts()

        elif self.group_mode == Ghost.Mode.SCARED:

            if self.move_timer >= Ghost.SCARED_TIME:
                self.__unpause__timer()
                self.sync_ghosts(paused=True)

        for ghost in self.ghost_list:
            ghost.group_mode = self.group_mode

    def sync_ghosts(self, paused=False):
        """ensures that all ghosts are in the same chase/scatter movement phase"""
        if paused:
            self.move_timer = 0

        for ghost in self.ghost_list:
            if ghost.mode is not Ghost.Mode.EATEN:

                # jailed ghosts can't have reset timers
                if not ghost.jailed:
                    ghost.move_timer = self.move_timer

                ghost.mode = self.group_mode
                ghost.new_path = True
                ghost.speed = ghost.SPEED
                ghost.point_value = ghost.INTIAL_POINT_VALUE

        if DEBUG:
            print(f"SYNCED: {self.group_mode}")

    def respawn_ghosts(self):
        """send the ghosts back to their spawn point"""
        for ghost in self.ghost_list:
            ghost.reset()

    def update_popups(self, delta_time):
        """checking popup timers and removing them as necessary"""
        for index in reversed(range(len(self.popups))):
            # if timer is up, remove from list
            if self.popups[index].update(delta_time):
                self.popups.pop(index)

    def get_pacman_direction(self):
        """returns what direction pacman is moving in"""
        difference_x = self.pacman.position[0] - self.pacman.last_pos[0]
        difference_y = self.pacman.position[1] - self.pacman.last_pos[1]

        # pacman only moves one direction at a time
        if difference_x:
            direction = ("x", 1) if difference_x > 0 else ("x", -1)

        else:
            direction = ("y", 1) if difference_y > 0 else ("y", -1)

        return direction

    def __increase__points(self):
        """when a ghost is eaten, the next ghost
        should be worth double the points"""
        for ghost in self.ghost_list:
            ghost.point_value *= 2

    def __scare__ghosts(self):
        """when a mega dot is eaten, ghosts have to go to scared mode"""
        for ghost in self.ghost_list:
            ghost.make_scared()
            
        self.__pause__timer()

    def __pause__timer(self):
        """scatter/chase iterations pause when ghosts are scared"""
        if self.group_mode is not Ghost.Mode.SCARED:
            self.paused_time = self.move_timer
            self.paused_mode = self.group_mode
            self.group_mode = Ghost.Mode.SCARED

        self.move_timer = 0
        

    def __unpause__timer(self):
        """resume ghost movement as normal when scared mode is over"""
        self.move_timer = self.paused_time
        self.group_mode = self.paused_mode
