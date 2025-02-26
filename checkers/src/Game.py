import os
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
        self.contest = False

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

        #ISH
        #Stack for undo and redo moves
        self.undo_stack = []
        self.redo_stack = []

    def player_move(self, from_pos: int, to_pos: int) -> bool:
        """
        The current player makes a move from a position to another if it's a legal move.
        This method also records the move in the historical list, grouping two moves per turn.
    
        :param from_pos: starting position of the move
        :type from_pos: int
        :param to_pos: target position of the move
        :type to_pos: int
    
        :return: True if the move is legal, False otherwise
        :rtype: bool
        """           
        if not self.Board.is_valid_move(self.current_player.color, from_pos, to_pos):
            print("Move is illegal")
            return False
        
        # Convert positions to Manoury notation
        manoury_from = self.bit_position_to_manoury(from_pos)
        manoury_to = self.bit_position_to_manoury(to_pos)
    
        if manoury_from == -1 or manoury_to == -1:
            print("Invalid move: Manoury conversion failed.")
            return False
    
        # Format the move
        move_record = f"{'W' if self.current_player.color == 'white' else 'B'} {manoury_from}-{manoury_to}"
    
        # Regroup moves into turns (two moves per entry in the history)
        if len(self.historical) == 0 or self.historical[-1].count(" ") >= 3:  
            # New tour
            tour_number = len(self.historical) + 1
            self.historical.append(f"{tour_number}. {move_record}")
        else:
            # Ajouter le coup du joueur noir au même tour
            self.historical[-1] += f" {move_record}"

        # Save the current state to the undo stack
        self.undo_stack.append(self.save_state())
        self.redo_stack.clear()


        # Play the move
        self.Board.make_move(self.current_player.color, from_pos, to_pos)
        self.print_historical()
    
        # Switch the player
        self.current_player = self.Player1 if self.current_player == self.Player2 else self.Player2
        return True

    def save_state(self):
        return {
            "current_player": self.current_player,
            "Board": self.Board.copy(),
            "historical": self.historical.copy(),
            "Player1": self.Player1.copy(),
            "Player2": self.Player2.copy(),
            "game_state": self.game_state.copy()
        }
    
    def restore_state(self, state):
        self.current_player = state["current_player"]
        self.Board = state["Board"]
        self.historical = state["historical"]
        self.Player1 = state["Player1"]
        self.Player2 = state["Player2"]
        self.game_state = state["game_state"]

    def undo(self):
        if not self.undo_stack:
            print("No moves to undo")
            return False

        # Save the current state to the redo stack
        self.redo_stack.append(self.save_state())

        # Restore the previous state from the undo stack
        previous_state = self.undo_stack.pop()
        self.restore_state(previous_state)
        return True
    
    def redo(self):
        if not self.redo_stack:
            print("No moves to redo")
            return False

        # Save the current state to the undo stack
        self.undo_stack.append(self.save_state())

        # Restore the next state from the redo stack
        next_state = self.redo_stack.pop()
        self.restore_state(next_state)
        return True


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
    

    def manoury_to_bit_position(self, manoury_number: int):
        """
        Converts a Manoury number (1 to (size*size)/2) to position in the bitboard (0 to size*size - 1).

        :param manoury_number: number between 1 to (size*size)/2
        :type manoury_number: int

        :return: Corresponding position in the bitboard.
        :rtype: int
        """
        if manoury_number < 1 or manoury_number > (self.Board.size*self.Board.size) / 2:
            print("The Manoury number must be between 1 and", (self.Board.size*self.Board.size) // 2)
            return
        
        # dynamic mapping calculation
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.Board.size * self.Board.size  # Total cells in bitboard
        
        for row in range(self.Board.size):  # Route of lines
            for col in range(self.Board.size):  # Column traversal
                bit_position = total_cells - 1 - (row * self.Board.size + col)  # Position in the bitboard
                if (row + col) % 2 == 1:  # Black box only
                    if current_manoury <= 50:
                        manoury_to_bit[current_manoury] = bit_position
                        current_manoury += 1

        return manoury_to_bit[manoury_number]
    
    

    def bit_position_to_manoury(self, bit_position: int) -> int:
        """
        Convert a bitboard position to a Manoury notation number.

        :param bit_position: Position in the bitboard (0 to size*size - 1)
        :type bit_position: int

        :return: Corresponding Manoury number
        :rtype: int
        """
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.Board.size * self.Board.size

        for row in range(self.Board.size):
            for col in range(self.Board.size):
                bit_pos = total_cells - 1 - (row * self.Board.size + col)
                if (row + col) % 2 == 1:  # Only black squares
                    if current_manoury <= (self.Board.size * self.Board.size) // 2:
                        manoury_to_bit[bit_pos] = current_manoury
                        current_manoury += 1

        return manoury_to_bit.get(bit_position, -1)  # Return -1 if invalid position


    def print_historical(self):
        """
        Print the game historical moves.
        """
        print("Game History:")
        for move in self.historical:
            print(move)

    def save_historical(self, filename):
        """
        Save the game historical to a file.

        :param filename: The name of the file to save the historical to.
        :type filename: str
        """
        # Directory where the save files are stored
        filename = "saves/" + filename + ".txt"
        if not os.path.exists("saves"):
            os.makedirs("saves")
        
        game_data = {"historical": self.historical }
        File.write_save_history(filename, game_data)
            
