import os
from .bitboard import Bitboard
from .Board import Board
from .Player import Player
from .AIPlayer import AIPlayer
from .Config import Config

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
            
        with open(filename, "w") as file:
            # Save the game
            file.write("# Save File\n")
            file.write(self.current_player.color + " # Color of the current player\n")
            file.write("Board : \n")
            board = self.Board.generate_board_display()
            string_board = ""
            for idx, row in enumerate(board):
                string_board += " ".join(row) + "\n"
            file.write(string_board)
            file.write("# End of Board\n")

            #TODO : Save historical
            #TODO : Save time of players
            #

            file.close()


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
        with open(filename, "r") as file:
            lines = file.readlines()
            color = lines[1].strip().split(" ")[0]
            print(color)
            board = []
            for line in lines[3:]:
                # Stop when the end of the board is reached
                if line.strip() == "# End of Board":
                    break
                board.append(line.strip().split(" "))
            size = len(board)
            game = game_class(size, False, None, False, None)

            # Load the board
            game.Board.white_pawns = Bitboard.grid_to_bitboard(board, "o", size)
            game.Board.black_pawns = Bitboard.grid_to_bitboard(board, "x", size)
            game.Board.white_queens = Bitboard.grid_to_bitboard(board, "O", size)
            game.Board.black_queens = Bitboard.grid_to_bitboard(board, "X", size)

            # Load the current player
            game.current_player = game.Player1 if color == game.Player1.color else game.Player2
            
            file.close()
        return game