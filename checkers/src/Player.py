class Player:
    def __init__(self, color: str, timer: int):
        """
        Initializes a player with a color and a timer.

        :param color: The color of the player. Can be "white" or "black".
        :param timer: The timer of the player in minutes.
        """
        self.color = color
        self.timer = timer
        self.forfeit = False  # If the player forfeits the game

    def forfeit_game(self):
        # Forfeit the game
        self.forfeit = True

    def start_timer(self):
        # Start the timer
        pass


    def print_player_info(self):
        print(f"Player {self.color} with timer: {self.timer}")

    def copy(self):
        new_player = Player(self.color, self.timer)
        # Copier les autres attributs de Player
        return new_player