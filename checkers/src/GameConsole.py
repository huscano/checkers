from .Game import Game
from .Config import Config
from .bitboard import Bitboard

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)
        self.replaymode = False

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
            print("  legal_moves - Display the legal moves")
            print("  replay - Replay an old game")
            print("  next - Next move in replay mode")
            print("  previous - Previous move in replay mode")
            print("  restartfrom - Restart the game from the current position in replay mode")

        elif self.is_manoury_format(command) and not self.replaymode:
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
                self.handle_end_game()
                    
        elif command == "s" and not self.replaymode:
            filename = input("Enter the name of the save file: ")
            save_history = input("Do you want to save the history? (y/n): ")
            if save_history == "y":
                self.save_game(filename, True)
            else:
                self.save_game(filename, False)

        elif command == "history" and not self.replaymode:
            self.handle_history()

        elif command == "sh" and not self.replaymode:
            filename = input("Enter the name of the save file: ")
            self.save_historical(filename)

        elif command == "undo" and not self.replaymode:
            cur_color_player = self.current_player.color
            accepting_undo = input(f"Are you ok with {cur_color_player} to undo his move? (y/n): ")
            if accepting_undo == 'y':
                if self.undo():
                    print("Undoing the last move.")
                    self.Board.display_board()
            else:
                print("Undo refused")

        elif command == "redo" and not self.replaymode:
            cur_color_player = self.current_player.color
            accepting_redo = input(f"Are you ok with {cur_color_player} to redo his move? (y/n): ")
            if accepting_redo == 'y':
                if self.redo():
                    print("Redoing the last move.")
                    self.Board.display_board()
            else:
                print("Redo refused")

        elif command == "resign" and not self.replaymode:
            cur_color_player = self.current_player.color
            self.handle_end_game(f"\nPlayer {cur_color_player} loses by resignation, the game is going to end\n")
            exit()

        elif command == "restart" and not self.replaymode:
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} loses by resignation, the game will restart\n")
            print("--> Game restarted\n")
            self.Board.reset_board()
            self.Board.display_board()

        elif command == "draw" and not self.replaymode:
            cur_color_player = self.current_player.color
            print(f"\nPlayer {cur_color_player} offers a draw\n")
            accepting_draw = input("Do you accept the draw? (y/n): ")
            if accepting_draw == 'y':
                print("Draw accepted, the game is going to end")
                exit()
            else:
                print("Draw refused")

        if command == "legal_moves" and not self.replaymode:
            legal_moves = self.Board.legal_moves(self.current_player.color)
            manoury_legal_moves = []
            for move, _ in legal_moves:
                moves = []
                for m in move:
                    moves.append(self.Board.bit_position_to_manoury(m))
                manoury_legal_moves.append(moves)
            print("Legal moves:")
            print(manoury_legal_moves)

        if command == "replay" and not self.replaymode:
            print("\nYou are going to replay an old game")
            filename = input("Enter the name of the file: \n")
            if self.load_historical(filename):
                print("\nHistorical file loaded successfully.")
                self.replaymode = True
                self.Board.reset_board()
                self.Board.display_board() 
            else:
                print("Failed to load historical file.")

        if command == "next" and self.replaymode:
            self.next()

        if command == "previous" and self.replaymode:
            self.previous()

        if command == "restartfrom" and self.replaymode:
            print("The game is restarting from this position")
            self.replaymode = False
            self.redo_stack.clear()
            self.undo_stack.clear()
            self.Board.display_board()
            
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
        print(f"\033[91m❌ Error: {message}\033[0m you can check the legal moves with the command 'legal_moves'")

    def handle_history(self):
        """
        Implementation of history display for console
        """
        print("Game History:")
        for move in self.historical:
            print(move)


    def handle_end_game(self, message: str):
        if self.blitz:
            self.current_player.end_timer()
        print(message)
        exit()


