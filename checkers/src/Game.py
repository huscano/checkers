import os
import sys
from .bitboard import Bitboard
from .Board import Board
from .Player import Player
from .AIPlayer import AIPlayer
from .Config import Config
from .File import File

class Game:
    def __init__(self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str):
        """
        Initializes a game with a board, players, and game state.

        :param size: The size of the board.
        :param blitz_mode: If the game is in blitz mode.
        :param timer: The timer of the players in minutes if the game is in blitz mode.
        :param ai_mode: If the game is in AI mode.
        :param ai_color: The color of the AI player.
        """
        self.Board = Board(size)

        self.blitz = blitz_mode
        if(blitz_mode):
            player_timer = timer
        else:
            player_timer = None
        
        self.ai_mode = ai_mode
        if(ai_mode):
            if ai_color == "W":
                self.Player1 = AIPlayer("white", player_timer)
                self.Player2 = Player("black", player_timer)
            elif ai_color == "B":
                self.Player1 = Player("white", player_timer)
                self.Player2 = AIPlayer("black", player_timer)
            elif ai_color == "A":
                self.Player1 = AIPlayer("white", player_timer)
                self.Player2 = AIPlayer("black", player_timer)
        else:
            self.Player1 = Player("white", player_timer)
            self.Player2 = Player("black", player_timer)

        # History of the game (moves played)
        self.historical = []
        self.current_player = self.Player1 if self.Player1.color == "white" else self.Player2

        self.game_state = {
            "current_player": None,  
            "time_J1": None,  
            "time_J2": None,  
            "bitboard_white_pawn": None, 
            "bitboard_black_pawn": None, 
            "bitboard_white_queen": None,  
            "bitboard_black_queen": None,  
            "historical": []  
        }

    def add_game_state(self, cur_player, bitboard_white_pawn, bitboard_black_pawn, bitboard_white_queen, bitboard_black_queen, historical, time_J1=None, time_J2=None):
        self.game_state["current_player"] = cur_player
        self.game_state["time_J1"] = time_J1
        self.game_state["time_J2"] = time_J2
        self.game_state["bitboard_white_pawn"] = bitboard_white_pawn
        self.game_state["bitboard_black_pawn"] = bitboard_black_pawn
        self.game_state["bitboard_white_queen"] = bitboard_white_queen
        self.game_state["bitboard_black_queen"] = bitboard_black_queen
        self.game_state["historical"] = historical

    def print_game_state(self):
        # For testing purposes
        print("Board :")
        self.Board.display_board()
        print("Blitz mode :", self.blitz)
        print("Player 1 :")
        self.Player1.print_player_info()
        print("Player 2 :")
        self.Player2.print_player_info()
        print("Ai mode :", self.ai_mode)
        print("Verbose mode :", Config.verbose)
        print("Debug mode :", Config.debug)
        print("Current player :", self.current_player.color)


    def save_game(self, filename : str, save_historical : bool):
        """
        Save the current game to a file to the saves directory.

        :param filename: The name of the file to save the game to.
        :type filename: str
        :param save_historical: If the historical of the game should be saved.
        :type save_historical: bool

        :rtype: None
        """        
        # Directory where the save files are stored
        filename = "saves/" + filename + ".txt"
        if not os.path.exists("saves"):
            os.makedirs("saves")

        game_data = {
            "current_player": self.current_player.color,
            "Blitz_mode": self.blitz,
            "AI_mode": self.ai_mode,
            "Player1": self.Player1,
            "Player2": self.Player2,
            "Board": self.Board.generate_board_display()
        }

        # Save the game
        File.write_save_file(filename, game_data)

        


    def load_game(filename: str, game_class: type):
        """
        Loads a game state from a file.

        :param filename: The name of the file to load the game from.
        :type filename: str

        :param game_class: The class of the game to load. (GameConsole/ GameGUI/ Game) 
        :type game_class: type

        :return: The game loaded from the file.
        :rtype: game_class
        """
        # Read the game data from the file
        game_data = File.read_save_file(filename)
        if game_data is None:
            return None
        
        # Create the game
        size = len(game_data["Board"])
        game = game_class(size, game_data["Blitz_mode"], None, game_data["AI_mode"], game_data["AI_color"])

        # Set the timers if the game is in blitz mode
        if game.blitz:
            game.Player1.timer = game_data["Player1"]
            game.Player2.timer = game_data["Player2"]

        # Load the board
        game.Board.white_pawns = Bitboard.grid_to_bitboard(game_data["Board"], "o", size)
        game.Board.black_pawns = Bitboard.grid_to_bitboard(game_data["Board"], "x", size)
        game.Board.white_queens = Bitboard.grid_to_bitboard(game_data["Board"], "O", size)
        game.Board.black_queens = Bitboard.grid_to_bitboard(game_data["Board"], "X", size)

        # Load the current player
        game.current_player = game.Player1 if game_data["current_player"] == game.Player1.color else game.Player2
        return game
            