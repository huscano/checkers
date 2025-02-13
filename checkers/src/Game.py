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
        current_player = self.Player1 if self.Player1.color == "white" else self.Player2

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

    def get_current_player(self):
        return self.current_player