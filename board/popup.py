import arcade

class Popup:
    """
    Score popups that appear throughout the game
    """
    TIME_LIMIT = 2

    def __init__(self, text, position):
        self.timer = 0
        self.text = arcade.Text(
            text,
            position[0],
            position[1],
            arcade.color.WHITE,
            font_size = 20,
            anchor_x="center"
        )

        self.display()



    def update(self, delta_time):
        """keeps the text timer going"""
        self.timer += delta_time

        if self.timer >= self.TIME_LIMIT:
            return True

        return False

    def display(self):
        self.text.draw()