"""
Script for creating gameboard
"""

import arcade

from config import (
    TILE_SIZE,
    LABEL_SIZE,
    SCORE_SIZE,
    LABEL_POSITION,
    SCORE_POSITION,
    HIGH_SCORE_POSITION,
    MARGIN,
    FILL_COLOR,
)

from board.walls import build_walls
from board.dots_and_fruits.dots import Dot
from board.dots_and_fruits.mega_dots import MegaDot
from board.screens import Leaderboard


class PacmanBoard:
    """class for representing the game board"""
    def __init__(self, level):

        self.level = level
        self.score = 0

        maze = self.level.maze
        cell_center = self.level.cell_center
        self.rows = self.level.rows
        self.cols = self.level.cols

        screen_width = self.level.screen_width
        # screen_height = self.level.screen_height
        # board_width = self.level.board_width
        board_height = self.level.board_height

        scores = Leaderboard().get_scores()

        # get the best score from the leaderboard
        if scores:
            self.high_score = scores[0][1]
        else:
            self.high_score = 0

        self.dots = Dot()
        self.dot_list = self.dots.create_dots(level)

        self.mega_dots = MegaDot()
        self.mega_dot_list = self.mega_dots.create_mega_dots(level)

        self.wall_list, self.ghost_wall_list = build_walls(maze, TILE_SIZE, cell_center)

        self.wall_fill_list = arcade.SpriteList()
        for wall in self.wall_list:
            self.wall_fill_list.append(
                arcade.SpriteSolidColor(
                    width=TILE_SIZE,
                    height=TILE_SIZE,
                    color=FILL_COLOR,
                    center_x=wall.center_x,
                    center_y=wall.center_y,
                )
            )

        self.high_score_label = arcade.Text(
            "HIGH SCORE",
            screen_width / 2,
            MARGIN + board_height + LABEL_POSITION,
            arcade.color.WHITE,
            font_size=LABEL_SIZE,
            anchor_x="center",
        )

        # Create the high-score number.
        self.high_score_number = arcade.Text(
            str(self.high_score),
            screen_width / 2,
            MARGIN + board_height + HIGH_SCORE_POSITION,
            arcade.color.WHITE,
            font_size=SCORE_SIZE,
            anchor_x="center",
        )

        self.current_score_label = arcade.Text(
            "CURRENT SCORE",
            MARGIN + SCORE_POSITION,
            MARGIN + board_height + LABEL_POSITION,
            arcade.color.WHITE,
            font_size=LABEL_SIZE,
            anchor_x="center",
        )

        # Create the current-score number on the left.
        self.current_score_number = arcade.Text(
            "0",
            MARGIN + SCORE_POSITION,
            MARGIN + board_height + HIGH_SCORE_POSITION,
            arcade.color.WHITE,
            font_size=SCORE_SIZE,
            anchor_x="center",
        )

        self.lives_remaining_label = arcade.Text(
            "LIVES REMAINING",
            screen_width - (MARGIN + SCORE_POSITION),
            MARGIN + board_height + LABEL_POSITION,
            arcade.color.WHITE,
            font_size=LABEL_SIZE,
            anchor_x="center",
        )

        # Create the current-score number on the left.
        self.lives_remaining_number = arcade.Text(
            "3",
            screen_width - (MARGIN + SCORE_POSITION),
            MARGIN + board_height + HIGH_SCORE_POSITION,
            arcade.color.WHITE,
            font_size=SCORE_SIZE,
            anchor_x="center",
        )

    # ---------------- Ross Edit -------------------
    # Draw maze
    def draw_maze(self):
        """draw the level on the screen"""
        self.wall_list.draw()
        self.wall_fill_list.draw()
        self.ghost_wall_list.draw()

    def update_high_score(self, current_score):
        """Raise the high score if player beats it"""
        if current_score > self.high_score:
            self.high_score = current_score
            self.high_score_number.text = str(self.high_score)

    def draw_header(self):
        """draw the high score and current score"""
        # Draw the existing text objects on the screen.
        self.high_score_label.draw()
        self.high_score_number.draw()
        self.current_score_label.draw()
        self.current_score_number.draw()
        self.lives_remaining_label.draw()
        self.lives_remaining_number.draw()

    def draw_dots(self):
        """draw the dots on the board"""
        self.dot_list.draw()
        self.mega_dot_list.draw()

    def draw(self):
        """draw the entire board"""
        self.draw_maze()
        self.draw_header()
        self.draw_dots()
