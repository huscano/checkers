from .Game import Game
from .Config import Config
from .AIPlayer import AIPlayer

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)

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

            # 1) Si c'est un AIPlayer, on génère son coup et on simule la commande
            if isinstance(self.current_player, AIPlayer):
                best_move = self.current_player.get_best_move(self.Board, self.current_player.depth)
                if best_move is None:
                    # Aucune coup légal => on peut vérifier la fin de partie
                    if self.check_end_game():
                        self.handle_end_game("No more moves for AI.")
                    return  # ou break, selon votre logique
                else:
                    # best_move => ex: ((from_pos, to_pos, ...), (cap1, cap2, ...))
                    move_seq, capture_seq = best_move

                    # On construit le "xx-yy" en ne prenant que le premier et dernier de move_seq
                    # s'il y a plusieurs sauts, votre code process_command ne le gère peut-être pas ?
                    # Soit on gère le multi-saut autrement, soit on ne prend que [0] et [-1].
                    from_bit = move_seq[0]
                    to_bit   = move_seq[-1]
                    from_manoury = self.Board.bit_position_to_manoury(from_bit)
                    to_manoury   = self.Board.bit_position_to_manoury(to_bit)

                    # Format comme "12-08" (toujours 2 chiffres par sécurité)
                    command = f"{from_manoury:02d}-{to_manoury:02d}"

                    # On appelle process_command, comme si l’IA l’avait tapé
                    self.process_command(command)

            else:
                # 2) Sinon, c'est un joueur humain : on continue avec le code habituel
                print(f"\n{self.current_player.color.upper()}, It's your turn to play\n")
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
                self.handle_end_game()
                    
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
            self.handle_end_game(f"\nPlayer {cur_color_player} loses by resignation, the game is going to end\n")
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
        print(f"\033[91m❌ Error: {message}\033[0m you can check the legal moves with the command 'legal'")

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


