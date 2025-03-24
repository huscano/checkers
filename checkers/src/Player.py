import time
import threading
from .Config import Config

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
        self.running = False  # Flag to control the timer thread
        self.timer_thread = None  # Thread instance

    def forfeit_game(self):
        """
        Forfeit the game.
        """
        self.forfeit = True

    def start_timer(self):
        """
        Start the timer of the player using a thread.
        """
        if Config.debug:
            print(f"Starting timer for {self.color} with {int(self.timer)} minutes")
        if not self.running:
            self.timer_thread = threading.Thread(target=self.run_timer)
            self.running = True
            self.timer_thread.start()
            

    def run_timer(self):
        """
        Run the timer of the player.
        """
        if Config.debug:
            print(f"Running timer for {self.color} with {int(self.timer)} minutes")
        while self.timer > 0 and self.running and not self.forfeit:
            seconds = self.timer * 60
            time.sleep(0.01)  # Sleep for 1 second
            # Update the timer
            seconds = seconds - 0.01
            self.timer = seconds / 60
            
        if self.timer == 0:
            self.forfeit_game()
        
    def end_timer(self):
        """
        End the timer of the player.
        """
        if Config.debug:
            print(f"Ending timer for {self.color}")
        self.running = False
        self.timer_thread.join()

    def print_player_info(self):
        """
        Print the information of the player.
        """        
        print(f"Player {self.color} with timer: {self.timer}")

    def print_timer(self):
        """
        Print the remaining time of the player.
        """
        seconds = self.timer * 60
        minutes = seconds // 60
        seconds = seconds % 60
        print(f"Time remaining for {self.color}: {int(minutes)} minutes {int(seconds)} seconds")

    def copy(self):
        new_player = Player(self.color, self.timer)
        # Copier les autres attributs de Player
        return new_player
