from .Game import Game
from .Config import Config
from .bitboard import Bitboard

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)
        self.count_insufficient_material_rule_1 = 0

#loop UI
    def run(self):
        if Config.debug:
            print("Debug : Print game state")
            print()
            self.print_game_state()
        else:
            self.Board.display_board()
        if self.blitz:
            self.current_player.start_timer()

        while True:

            print(f"\n{self.current_player.color.upper()}, It's your turn to play\n")
            
            #is_capture = self.Board.display_all_valid_moves(self.current_player.color, silent=True)

            # if is_capture != 0 :
            #     print("\n🛑 Capture required !")
            #     print("💡 You have two choices :")
            #     print("   - 📍 Enter the final finish position of a chained capture. \n      ex : Piece in 27 : \n            Possible captures  : [27, 18, 9, 2]  -> 27-02")
            #     print("   - 🔁 Enter each capture one by one starting with the first one. \n     ex : Piece in 27 : \n            Possible capture  : [27, 18, 9, 2] \n            first 27-18\n            then 18-09\n            ...\n            until the last one 09-02")
            #     print("   ⚠️ Attention : If an additional capture is possible after the first, you should continue.\n")

            # # Afficher les coups et prises possibles
            #self.Board.display_all_valid_moves(self.current_player.color)

            command = input("Enter your command: ")
            self.process_command(command)

#interaction user
    def process_command(self, command):
        """
        Read and perform the command input by user

        Command accepted are :

        - q for quit the game
        - h for print the help
        - xx-yy two manoury number separate by '-' (Example '31-27')
        - s for save the game
        - history for print the historical
        - sh for save the historical
        - undo for undo the last move
        - redo for redo the last move

        :param command: string representing the action that the user want to perform
        :type command: str
        """        
        if command == "q":
            if self.blitz:
                self.current_player.end_timer()
            print("Exiting the game.")
            exit()

        elif command == "h":
            print("Help:")
            print("  q  - Quit the game")
            print("  h - Display this help message")
            print("  xx-xx - Play a move")
            print("  s - Save the game")
            print("  history - Display the historical")
            print("  sh - Save the historical")
            print("  undo - Undo the last move")
            print("  redo - Redo the last move")
            print("  resign - Resign the game")
            print("  restart - Restart the game")
            print("  draw - Offer a draw")

        elif self.is_manoury_format(command):
            xx, yy = map(int, command.split('-'))
            cur_pos = self.Board.manoury_to_bit_position(xx)
            next_pos = self.Board.manoury_to_bit_position(yy)
            cur_color_player = self.current_player.color
            print(f"Player {cur_color_player} is playing {xx} -> {yy}")
            if self.player_move(cur_pos, next_pos):
                if self.contest:
                    self.Board.display_board()
                    print("Closing the game.")
                    exit()
                self.Board.display_board()
                if self.blitz:
                    self.current_player.print_timer()
                if self.check_end_game():
                    print("Game is Over\n")
                    if self.blitz:
                        self.current_player.end_timer()
                    ##ISH
                    exit() # -> PK ca exit pas
                    
        elif command == "s":
            filename = input("Enter the name of the save file: ")
            save_history = input("Do you want to save the history? (y/n): ")
            if save_history == "y":
                self.save_game(filename, True)
            else:
                self.save_game(filename, False)

        elif command == "history":
            self.handle_history()

        elif command == "sh":
            filename = input("Enter the name of the save file: ")
            self.save_historical(filename)

        elif command == "undo":
            cur_color_player = self.current_player.color
            accepting_undo = input(f"Are you ok with {cur_color_player} to undo his move? (y/n): ")
            if accepting_undo == 'y':
                if self.undo():
                    print("Undoing the last move.")
                    self.Board.display_board()
            else:
                print("Undo refused")

        elif command == "redo":
            cur_color_player = self.current_player.color
            accepting_redo = input(f"Are you ok with {cur_color_player} to redo his move? (y/n): ")
            if accepting_redo == 'y':
                if self.redo():
                    print("Redoing the last move.")
                    self.Board.display_board()
            else:
                print("Redo refused")

        elif command == "resign":
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} loses by resignation, the game is going to end\n")
            exit()

        elif command == "restart":
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} loses by resignation, the game will restart\n")
            print("--> Game restarted\n")
            self.Board.reset_board()
            self.Board.display_board()

        elif command == "draw":
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} offers a draw\n")
            accepting_draw = input("Do you accept the draw? (y/n): ")
            if accepting_draw == 'y':
                print("Draw accepted, the game is going to end")
                exit()
            else:
                print("Draw refused")

        if command == "legal_moves":
            legal_moves = self.Board.legal_moves(self.current_player.color)
            manoury_legal_moves = []
            for move, _ in legal_moves:
                moves = []
                for m in move:
                    moves.append(self.Board.bit_position_to_manoury(m))
                manoury_legal_moves.append(moves)
            print("Legal moves:")
            print(manoury_legal_moves)
        else:
            print(f"Unknown command: {command}")

    def is_manoury_format(self, command):
        """
        Use in process_command() function to know if the user input is a move that he want to perform

        :param command: string representing the action that the user want to perform
        :type command: str

        :return: True if the command is a Manoury_number-Manouty_number, False otherwise
        :rtype: bool
        """
        import re
        return re.match(r'^\d{2}-\d{2}$', command) is not None

    def handle_error(self, message: str):
        """
        Implementation of error display for console
        
        :param message: The error message
        :type message: str
        """
        print(f"\033[91m❌ Error: {message}\033[0m")

    def handle_history(self):
        """
        Implementation of history display for console
        """
        print("Game History:")
        for move in self.historical:
            print(move)


### --> END GAME RULES <-- ###
#Fin gain/perte si :
#   - abandon -> resign/restart dans process_command
#   - peut plus bouger -> no_more_moves
#   - plus de pion -> no_more_pieces
#   - Plus de temps si blitz mode -> no_more_time
#Fin egal si :
#   - 3 fois la meme position -> threefold_repetition
#   - 25 coup sans prise/déplacement pion -> twenty_five_move_rule
#   - 3 pièce(dont au moins une dame) contre 1 dame -> insufficient_material_rule_1
#   - 2 dame contre 1 ou 1 dame contre 1 -> insufficient_material_rule_2
    def check_end_game(self):
        """"
        Check if the game is finished and display the result

        :return: True if the game is finished, False otherwise
        :rtype: bool
        """    
        if self.no_more_pieces():
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} Loose because he has no more pieces\n") 
            return True
    
        elif self.no_more_moves():
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} Loose because he has no more moves possible\n") 
            return True        
        
        elif self.threefold_repetition():
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} Loose by threefold repetition rule\n")
            return True
        
        elif self.twenty_five_move_rule():
            print(f"\nDraw by fifty-move rule\n")
            return True
        
        elif self.insufficient_material_rule_1():
            print(f"\nDraw by insufficient material first rule\n")
            return True
        
        elif self.insufficient_material_rule_2():
            print(f"\nDraw by insufficient material second rule\n")
            return True
        
        #ONLY BLITZ MODE
        elif self.no_more_time() == 1:
            cur_color_player = self.Player1.color
            print(f"\nPlayer {cur_color_player} Loose because the timer ended\n")
            return True
        
        elif self.no_more_time() == 2:
            cur_color_player = self.Player2.color
            print(f"\nPlayer {cur_color_player} Loose because the timer ended\n")
            return True
        
        else:
            return False
        
    def no_more_moves(self):
        """
        Check if the current player has no more moves possible

        :return: True if the current player has no more moves possible, False otherwise
        :rtype: bool
        """
        valid_moves = []

        pieces = self.Board.white_pawns | self.Board.white_queens if self.current_player.color == "white" else self.Board.black_pawns | self.Board.black_queens

        legal_moves = self.Board.legal_moves(self.current_player.color)

        return legal_moves == []

    def no_more_pieces(self):
        """
        Check if the opponent has no more pieces

        :return: True if the opponent has no more pieces, False otherwise
        :rtype: bool
        """
        if self.current_player.color == "white":
            return self.Board.white_pawns == 0 and self.Board.white_queens == 0
        elif self.current_player.color == "black":
            return self.Board.black_pawns == 0 and self.Board.black_queens == 0
        
    def threefold_repetition(self):
        """
        Check if the same position has been repeated 3 times.

        :return: True if the same position has been repeated 3 times, False otherwise.
        :rtype: bool
        """
        current_state = (
            self.Board.white_pawns,
            self.Board.white_queens,
            self.Board.black_pawns,
            self.Board.black_queens
        )

        #creer liste board_states si inexistante
        if not hasattr(self, "board_states"):
            self.board_states = []  

        self.board_states.append(current_state)
        count = self.board_states.count(current_state)
        return count >= 3
    
    def twenty_five_move_rule(self):
        """
        Check if there has been 25 moves without capture or pawn movement.

        :return: True if there has been 25 moves without capture or pawn movement, False otherwise.
        :rtype: bool
        """
        current_state = (
            self.Board.white_pawns,
            self.Board.black_pawns,
            self.Board.white_queens,
            self.Board.black_queens
        )

        #creer liste boamove_history si inexistante
        if not hasattr(self, "move_history"):
            self.move_history = []  

        self.move_history.append(current_state)

        if len(self.move_history) > 26:
            self.move_history.pop(0)

        if len(self.move_history) == 26:
            for i in range(1, len(self.move_history)):

                if (
                    #verif pions bougent pas
                    (self.move_history[i][0] != self.move_history[i - 1][0] or 
                     self.move_history[i][1] != self.move_history[i - 1][1]
                     )and(
                    #verif pas de capture
                     self.Board.bit_count(self.move_history[i][0]) != self.Board.bit_count(self.move_history[i - 1][0]) or
                     self.Board.bit_count(self.move_history[i][1]) != self.Board.bit_count(self.move_history[i - 1][1]) or
                     self.Board.bit_count(self.move_history[i][2]) != self.Board.bit_count(self.move_history[i - 1][2]) or
                     self.Board.bit_count(self.move_history[i][3]) != self.Board.bit_count(self.move_history[i - 1][3]))
                ):
                    return False

            return True

        return False
    
    def insufficient_material_rule_1(self):
        """
        Check if there are 3 pieces (with at least one queen) against 1 queen,
        and both players have played 16 more moves.

        :return: True if the condition is met, False otherwise
        :rtype: bool
        """
        if self.current_player.color == "white":
            if (
                (self.Board.bit_count(self.Board.black_pawns) == 0 and self.Board.bit_count(self.Board.black_queens) == 3) or 
                (self.Board.bit_count(self.Board.black_pawns) == 1 and self.Board.bit_count(self.Board.black_queens) == 2) or 
                (self.Board.bit_count(self.Board.black_pawns) == 2 and self.Board.bit_count(self.Board.black_queens) == 1)
                ) and (
                self.Board.bit_count(self.Board.white_pawns) == 0 and self.Board.bit_count(self.Board.white_queens) == 1
                ):
                
                self.count_insufficient_material_rule_1 += 1

            if self.count_insufficient_material_rule_1 >= 16:
                return True
            
        elif self.current_player.color == "black":
            if (
                (self.Board.bit_count(self.Board.white_pawns) == 0 and self.Board.bit_count(self.Board.white_queens) == 3) or 
                (self.Board.bit_count(self.Board.white_pawns) == 1 and self.Board.bit_count(self.Board.white_queens) == 2) or 
                (self.Board.bit_count(self.Board.white_pawns) == 2 and self.Board.bit_count(self.Board.white_queens) == 1)
                ) and (
                self.Board.bit_count(self.Board.black_pawns) == 0 and self.Board.bit_count(self.Board.black_queens) == 1
                ):
                
                self.count_insufficient_material_rule_1 += 1
                
            if self.count_insufficient_material_rule_1 >= 16:
                return True
            
        return False
    
    def insufficient_material_rule_2(self):
        """
        Check if there are 2 queens against 1 queen, or 1 queen against 1 queen

        :return: True if the condition is met, False otherwise
        :rtype: bool
        """
        if self.current_player.color == "white":
            if (
                (self.Board.bit_count(self.Board.black_pawns) == 0 and self.Board.bit_count(self.Board.black_queens) == 2) or 
                (self.Board.bit_count(self.Board.black_pawns) == 0 and self.Board.bit_count(self.Board.black_queens) == 1)
                ) and (
                self.Board.bit_count(self.Board.white_pawns) == 0 and self.Board.bit_count(self.Board.white_queens) == 1
                ):
                return True
            
        elif self.current_player.color == "black":
            if (
                (self.Board.bit_count(self.Board.white_pawns) == 0 and self.Board.bit_count(self.Board.white_queens) == 2) or 
                (self.Board.bit_count(self.Board.white_pawns) == 0 and self.Board.bit_count(self.Board.white_queens) == 1)
                ) and (
                self.Board.bit_count(self.Board.black_pawns) == 0 and self.Board.bit_count(self.Board.black_queens) == 1
                ):
                return True
            
        return False
    
    def no_more_time(self):
        """
        Check if the timer has ended

        :return: True if the timer has ended, False otherwise
        :rtype: bool
        """
        if self.blitz == True:
            if self.Player1.timer <= 0:
                return 1
            elif self.Player2.timer <= 0:
                return 2
        return 0