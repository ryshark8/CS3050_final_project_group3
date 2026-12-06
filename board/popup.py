"""Text popups for the board"""

import arcade


class Popup:
    """
    Score popups that appear throughout the game
    """

    TIME_LIMIT = 1

    def __init__(self, text, position):
        self.timer = 0
        self.text = arcade.Text(
            text,
            position[0],
            position[1],
            arcade.color.WHITE,
            font_size=10,
            anchor_x="center",
        )

    def update(self, delta_time):
        """keeps the text timer going"""
        self.timer += delta_time

        if self.timer >= self.TIME_LIMIT:
            return True

        return False

    def draw(self):
        """draw the text"""
        self.text.draw()
