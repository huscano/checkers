"""Player class for the checkers game."""
import time
import threading
from .Config import Config


class Player:
    """Class representing a player in the checkers game."""

    def __init__(self, color: str, timer: int):
        """
        Initializes a player with a color and a timer.

        :param color: The color of the player. Can be "white" or "black".
        :type color: str
        :param timer: The timer of the player in minutes.
        :type timer: int
        """
        self.color = color
        self.timer = timer
        self.forfeit = False  # If the player forfeits the game
        self.running = False  # Flag to control the timer thread
        self.timer_thread = None  # Thread instance
        self.opponent_color = lambda: "white" if self.color == "black" else "black"
        self.is_ai = False
        self.on_time_up_callback = None

    def set_on_time_up_callback(self, callback):
        """Set the callback to be called when the time is up to 0.

        :param callback: The callback function to be called when the time is up.
        :type callback: function
        """
        self.on_time_up_callback = callback

    def forfeit_game(self):
        """
        Forfeit the game.
        """
        self.forfeit = True

    def start_timer(self):
        """
        Start the timer of the player using a thread.
        """
        Config.logger.debug(  # pylint: disable=logging-not-lazy
            Config._("Starting timer for %s with %d minutes")
            % (self.color, int(self.timer))
        )
        if not self.running:
            self.timer_thread = threading.Thread(target=self.run_timer)
            self.running = True
            self.timer_thread.start()

    def run_timer(self):
        """
        Run the timer of the player.
        """
        Config.logger.debug(  # pylint: disable=logging-not-lazy
            Config._("Running timer for %s with %d minutes")
            % (self.color, int(self.timer))
        )
        while self.timer > 0 and self.running and not self.forfeit:
            time.sleep(0.2)
            self.timer -= 0.2 / 60

        if self.timer <= 0:
            self.timer = 0
            self.forfeit = True
            if self.on_time_up_callback is not None:
                self.on_time_up_callback(self)

        Config.logger.debug(
            Config._("Timer ended for %s") % self.color
        )  # pylint: disable=logging-not-lazy

    def end_timer(self):
        """
        End the timer of the player.
        """
        Config.logger.debug(
            Config._("Ending timer for %s") % self.color
        )  # pylint: disable=logging-not-lazy
        self.running = False
        if self.timer_thread:
            self.timer_thread.join()

    def print_player_info(self):
        """
        Print the information of the player.
        """
        print(Config._("Player %s with timer: %s") % (self.color, self.timer))

    def print_timer(self):
        """
        Print the remaining time of the player.
        """
        seconds = self.timer * 60
        minutes = seconds // 60
        seconds = seconds % 60
        print(
            Config._("Time remaining for %s: %d minutes %d seconds")
            % (self.color, int(minutes), int(seconds))
        )

    def copy(self):
        """ "
        Create a copy of the player.
        """
        new_player = Player(self.color, self.timer)
        return new_player
