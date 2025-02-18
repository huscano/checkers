import os
import re
import sys
from tabnanny import check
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
            if self.blitz:
                file.write("# Blitz mode\n")
                file.write(str(self.Player1.timer) + " # Timer of Player1\n")
                file.write(str(self.Player2.timer) + " # Timer of Player2\n")
            if self.ai_mode:
                file.write("# AI mode\n")
                if isinstance(self.Player1, AIPlayer) and not isinstance(self.Player2, AIPlayer):
                    file.write("W # AI color\n")
                elif not isinstance(self.Player1, AIPlayer) and isinstance(self.Player2, AIPlayer):
                    file.write("B # AI color\n")
                else:
                    file.write("A # AI color\n")
            file.write("Board : \n")
            board = self.Board.generate_board_display()
            string_board = ""
            for idx, row in enumerate(board):
                string_board += " ".join(row) + "\n"
            file.write(string_board)
            file.write("# End of Board\n")

            #TODO : Save historical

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
        # Game variables
        blitz = False
        timer1 = None
        timer2 = None
        ai_mode = False
        ai_color = None

        # Check if the file is correctly formatted
        if not Game.check_format_file(filename):
            return None

        with open(filename, "r") as file:
            lines = file.readlines()
            color = lines[1].strip().split(" ")[0]
            index = 2
            # Check if the save file contains blitz mode or AI mode
            while lines[index].strip() != "Board :":
                # Check if the game is in blitz mode
                if lines[index].strip() == "# Blitz mode":
                    blitz = True
                    timer1 = int(lines[index + 1].strip().split(" ")[0])
                    timer2 = int(lines[index + 2].strip().split(" ")[0])
                    index += 3
                    
                # Check if the game is in AI mode
                if lines[index].strip() == "# AI mode":
                    ai_mode = True
                    ai_color = lines[index + 1].strip().split(" ")[0]
                    index += 2
                    
            # Load the board
            board = []
            for line in lines[index+1:]:
                # Stop when the end of the board is reached
                if line.strip() == "# End of Board":
                    break
                board.append(line.strip().split(" "))
            size = len(board)

            # Create the game
            game = game_class(size, blitz, None, ai_mode, ai_color)

            # Set the timers if the game is in blitz mode
            if game.blitz:
                game.Player1.timer = timer1
                game.Player2.timer = timer2

            # Load the board
            game.Board.white_pawns = Bitboard.grid_to_bitboard(board, "o", size)
            game.Board.black_pawns = Bitboard.grid_to_bitboard(board, "x", size)
            game.Board.white_queens = Bitboard.grid_to_bitboard(board, "O", size)
            game.Board.black_queens = Bitboard.grid_to_bitboard(board, "X", size)

            # Load the current player
            game.current_player = game.Player1 if color == game.Player1.color else game.Player2
            
            file.close()
            return game
            
    def check_format_file(filename: str) -> bool:
        """
        Check the format of the save file.

        :param filename: The name of the file to check the format.
        :type filename: str

        :return: True if the file is correctly formatted, False otherwise.
        :rtype: bool
        """
        with open(filename, "r") as file:
            lines = file.readlines()
            if len(lines) < 12:
                print("Error: The file is too short.", file=sys.stderr)
                return False
            if lines[0].strip() != "# Save File":
                print("Error: The file must start with '# Save File'.", file=sys.stderr)
                return False
            if lines[1].strip().split(" ")[0] not in ["white", "black"]:
                print("Error: The color of the current player must be 'white' or 'black' in line 2.", file=sys.stderr)
                return False
            index = 2
            # Check if the save file contains blitz mode or AI mode
            while lines[index].strip() != "Board :":
                # Check Blitz mode
                if lines[index].strip() != "# Blitz mode" or lines[index].strip() != "# AI mode":
                    print(f"Error: File is badly formatted, this section/lines {index+1} shouldn't exist ", file=sys.stderr)
                    return False
                if lines[index].strip() == "# Blitz mode":
                    if lines[index + 2].strip() != "Board :":
                        print("Error: Section Blitz mode is badly formatted.", file=sys.stderr)
                        return False
                    timer1 = int(lines[index + 1].strip().split(" ")[0])
                    timer2 = int(lines[index + 2].strip().split(" ")[0])
                    if timer1 <= 0:
                        print(f"The timer must be greater than 0 in line {index + 2}.", file=sys.stderr)
                        return False
                    elif timer2 <= 0:
                        print(f"The timer must be greater than 0 in line {index + 3}.", file=sys.stderr)
                        return False
                    index += 3
                    
                # Check AI mode
                if lines[index].strip() == "# AI mode":
                    if lines[index + 2].strip() != "Board :":
                        print("Error: Section AI mode is badly formatted.", file=sys.stderr)
                        return False
                    ai_color = lines[index + 1].strip().split(" ")[0]
                    if ai_color not in ["W", "B", "A"]:
                        print(f"The AI color must be 'W', 'B' or 'A' in line {index + 1}.", file=sys.stderr)
                        return False
                    index += 2
           # Check the board
            board = []
            valid_characters = {'_', 'x', 'X', 'o', 'O'}
            board_index = index + 2 
            for line in lines[index+1:]:
                # Stop when the end of the board is reached
                if line.strip() == "# End of Board":
                    break
                row = line.strip().split(" ")
                # Check if the board contains only valid characters
                if not all(cell in valid_characters for cell in row):
                    print(f"Error: Invalid character in board at line {board_index}.", file=sys.stderr)
                    return False
                board.append(line.strip().split(" "))
                board_index += 1
            size = len(board)
            if size != 8 and size != 10 and size != 12:
                print(f"Error: Invalid board size at line {index + 1}.", file=sys.stderr)
                return False
            if any(len(row) != size for row in board):
                print(f"Error: Invalid board size at line {index + 1}.", file=sys.stderr)
                return False
            return True