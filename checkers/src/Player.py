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
        self.is_ai = False  
        self.opponent_color = lambda: "white" if self.color == "black" else "black"

        # -- On ajoute un callback que l'on pourra setter depuis Game
        self.on_time_up_callback = None

    def set_on_time_up_callback(self, callback):
        """
        Permet à la classe Game (ou autre) de nous donner la fonction
        à appeler quand le temps arrive à 0.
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
        if Config.debug:
            print(Config._("Starting timer for %s with %d minutes") % (self.color, int(self.timer)))
        if not self.running:
            self.timer_thread = threading.Thread(target=self.run_timer)
            self.running = True
            self.timer_thread.start()
            
    def run_timer(self):
        """
        Run the timer of the player.
        """
        if Config.debug:
            print(Config._("Running timer for %s with %d minutes") % (self.color, int(self.timer)))

        while self.timer > 0 and self.running and not self.forfeit:
            # On dort un peu, puis on actualise le timer
            time.sleep(0.2)  # on peut ajuster la précision
            self.timer -= 0.2/60  # décrémentation en minutes

        # Si on sort de la boucle parce que self.timer <= 0, on signale la fin
        if self.timer <= 0:
            self.timer = 0
            self.forfeit = True  # ou un autre indicateur
            if self.on_time_up_callback is not None:
                # On notifie le jeu
                self.on_time_up_callback(self)
        
        if Config.debug:
            print(Config._("Timer ended for %s") % self.color)
        
    def end_timer(self):
        """
        End the timer of the player.
        """
        if Config.debug:
            print(Config._("Ending timer for %s") % self.color)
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
        print(Config._("Time remaining for %s: %d minutes %d seconds") % (self.color, int(minutes), int(seconds)))

    def copy(self):
        new_player = Player(self.color, self.timer)
        # Copier les autres attributs de Player
        return new_player