from .Board import Board
from .Player import Player
from .AIPlayer import AIPlayer
from .Config import Config

class Game:
    def __init__(self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str):
        """
        Initializes a game with a board, players, and game state.

        :param size: The size of the board.
        :type size: int

        :param blitz_mode: If the game is in blitz mode.
        :type blitz_mode: bool

        :param timer: The timer of the players in minutes if the game is in blitz mode.
        :type timer: int

        :param ai_mode: If the game is in AI mode.
        :type ai_mode: bool

        :param ai_color: The color of the AI player.
        :type ai_color: str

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

    def player_move(self, from_pos: int, to_pos: int ):
        if not self.Board.is_legal_move(self.current_player.color, from_pos, to_pos):
            print("Move is illegal")
            return
        self.Board.make_move(self.current_player.color, from_pos, to_pos)
        self.current_player = self.Player1 if self.current_player == self.Player2 else self.Player2
        
        


    def add_game_state(self, cur_player: str, bitboard_white_pawn: int, bitboard_black_pawn: int, bitboard_white_queen: int, bitboard_black_queen: int, historical: list, time_J1=None, time_J2=None):
        """
        Add a state in the game_state dict

        :param cur_player: Current player (J1 or J2)
        :type size: str

        :param bitboard_white_pawn: The bitboard representing white pawn
        :type bitboard_white_pawn: int

        :param bitboard_black_pawn: The bitboard representing black pawn
        :type bitboard_black_pawn: int

        :param bitboard_white_queen: The bitboard representing white queen
        :type bitboard_white_queen: int

        :param bitboard_black_queen: The bitboard representing black queen
        :type bitboard_black_queen: int

        :param historical: history of shots played
        :type historical: list

        :param time_J1: time remaining to player 1 (if blitz mode is active, None otherwise)
        :type time_J1: int

        :param time_J2: time remaining to player 2 (if blitz mode is active, None otherwise)
        :type time_J2: int


        """
        self.game_state["current_player"] = cur_player
        self.game_state["time_J1"] = time_J1
        self.game_state["time_J2"] = time_J2
        self.game_state["bitboard_white_pawn"] = bitboard_white_pawn
        self.game_state["bitboard_black_pawn"] = bitboard_black_pawn
        self.game_state["bitboard_white_queen"] = bitboard_white_queen
        self.game_state["bitboard_black_queen"] = bitboard_black_queen
        self.game_state["historical"] = historical

    def print_game_state(self):
        """
        Function only use for testing purpose
        """
        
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
        """
        Return the current player

        :return: current player
        :rtype: Player
        """
        return self.current_player