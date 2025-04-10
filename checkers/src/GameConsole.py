"""
GameConsole Module

This module contains the `GameConsole` class, which extends the `Game` class
to provide a console-based user interface for playing a checkers game. It
handles user interactions, AI moves, and game commands such as saving, undoing,
redoing, and displaying the game history.
"""
import logging
import sys
from .Game import Game
from .Config import Config
from .AIPlayer import AIPlayer


class GameConsole(Game):
    """
    The GameConsole class provides a console-based interface for playing a checkers game.

    It extends the Game class and includes methods for handling user interactions,
    processing commands, managing AI moves, and displaying the game state. This class
    supports features such as saving and loading games, undoing and redoing moves,
    and replaying historical games.
    """

    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        """
        Initialize the GameConsole instance.
        :param size: The size of the game board.
        :type size: int
        :param blitz_mode: Whether the game is in blitz mode.
        :type blitz_mode: bool
        :param timer: The timer duration for blitz mode.
        :type timer: int
        :param ai_mode: Whether AI is enabled.
        :type ai_mode: bool
        :param ai_color: The color assigned to the AI player.
        :type ai_color: str
        """
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)
        self.replaymode = False

    # loop UI
    def run(self):
        """
        Main loop of the game, where players take turns to play.
        """
        if Config.logger and Config.logger.level == logging.DEBUG:
            Config.logger.debug(Config._("Print game state"))
            self.print_game_state()
        else:
            self.Board.display_board()
        if self.blitz:
            self.current_player.start_timer()

        while True:
            if isinstance(self.current_player, AIPlayer):
                print(Config._("%s's turn to play") % Config._(self.current_player.color))
                best_move = self.current_player.mode(self)
                print(
                    Config._("AIPlayer %s is playing %s -> %s")
                    % (Config._(self.current_player.color), best_move[0], best_move[-1])
                )
                if best_move == [] or best_move is None:
                    # Aucune coup légal => on peut vérifier la fin de partie
                    if self.check_end_game():
                        self.handle_end_game("No more moves for AI.")
                    return
                # On construit le "xx-yy" en ne prenant que le premier et
                #     dernier de move_seq
                # s'il y a plusieurs sauts, votre code process_command ne
                #     le gère peut-être pas ?
                # Soit on gère le multi-saut autrement, soit on ne prend
                #     que [0] et [-1].
                from_manoury = self.Board.bit_position_to_manoury(best_move[0])
                to_manoury = self.Board.bit_position_to_manoury(best_move[-1])

                # Format comme "12-08" (toujours 2 chiffres par sécurité)
                command = f"{from_manoury:02d}-{to_manoury:02d}"

                # On appelle process_command, comme si l’IA l’avait tapé
                self.process_command(command)

            else:
                print(Config._("%s's turn to play") % Config._(self.current_player.color))
                command = input(Config._("Enter your command: "))
                self.process_command(command)

    # interaction user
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
            print(Config._("Exiting the game."))
            sys.exit()

        elif command == "h":
            print(Config._("Help:"))
            print(Config._("  q  - Quit the game"))
            print(Config._("  h  - Display this help message"))
            print(Config._("  xx-xx - Play a move"))
            print(Config._("  s  - Save the game"))
            print(Config._("  history - Display the historical"))
            print(Config._("  sh - Save the historical"))
            print(Config._("  undo - Undo the last move"))
            print(Config._("  redo - Redo the last move"))
            print(Config._("  resign - Resign the game"))
            print(Config._("  restart - Restart the game"))
            print(Config._("  draw - Offer a draw"))
            print(Config._("  legal_moves - Display the legal moves"))
            print(Config._("  replay - Replay an old game"))
            print(Config._("  next - Next move in replay mode"))
            print(Config._("  previous - Previous move in replay mode"))
            print(
                Config._(
                    "  restartfrom - Restart the game from the current position in replay mode"
                )
            )

        elif self.is_manoury_format(command) and not self.replaymode:
            start_position, end_position = map(int, command.split("-"))
            cur_pos = self.Board.manoury_to_bit_position(start_position)
            next_pos = self.Board.manoury_to_bit_position(end_position)
            cur_color_player = self.current_player.color
            print(
                Config._("Player %s is playing %s -> %s")
                % (Config._(cur_color_player), start_position, end_position)
            )
            if self.player_move(cur_pos, next_pos):
                if self.contest:
                    self.Board.display_board()
                    print(Config._("Closing the game."))
                    sys.exit()
                self.Board.display_board()
                if self.blitz:
                    self.current_player.print_timer()
                if self.check_end_game() is not None:
                    self.handle_end_game(self.end_message)

        elif command == "s" and not self.replaymode:
            filename = input(Config._("Enter the name of the save file: "))
            save_history = input(Config._("Do you want to save the history? (y/n): "))
            if save_history == "y":
                self.save_game(filename, True)
            else:
                self.save_game(filename, False)

        elif command == "history" and not self.replaymode:
            self.handle_history()

        elif command == "sh" and not self.replaymode:
            filename = input(Config._("Enter the name of the save file: "))
            self.save_historical(filename)

        elif command == "undo" and not self.replaymode:
            cur_color_player = self.current_player.color
            accepting_undo = input(
                Config._("Are you ok with %s to undo his move? (y/n): ")
                % Config._(cur_color_player)
            )
            if accepting_undo == "y":
                if self.undo():
                    if isinstance(self.current_player, AIPlayer):
                        self.undo()
                    print(Config._("Undoing the last move."))
                    self.Board.display_board()
            else:
                print(Config._("Undo refused"))

        elif command == "redo" and not self.replaymode:
            cur_color_player = self.current_player.color
            accepting_redo = input(
                Config._("Are you ok with %s to redo his move? (y/n): ")
                % Config._(cur_color_player)
            )
            if accepting_redo == "y":
                if self.redo():
                    print(Config._("Redoing the last move."))
                    self.Board.display_board()
            else:
                print(Config._("Redo refused"))

        elif command == "resign" and not self.replaymode:
            cur_color_player = self.current_player.color
            self.handle_end_game(
                Config._("\nPlayer %s loses by resignation, the game is going to end\n")
                % Config._(cur_color_player)
            )
            sys.exit()

        elif command == "restart" and not self.replaymode:
            cur_color_player = self.current_player.color
            print(
                Config._("Player %s loses by resignation, the game will restart")
                % Config._(cur_color_player)
            )
            print(Config._("Game restarted"))
            self.Board.reset_board()
            self.Board.display_board()

        elif command == "draw" and not self.replaymode:
            cur_color_player = self.current_player.color
            print(Config._("\nPlayer %s offers a draw\n") % Config._(cur_color_player))
            accepting_draw = input(Config._("Do you accept the draw? (y/n): "))
            if accepting_draw == "y":
                print(Config._("Draw accepted, the game is going to end"))
                sys.exit()
            else:
                print(Config._("Draw refused"))

        elif command == "legal_moves" and not self.replaymode:
            legal_moves = self.Board.legal_moves(self.current_player.color)
            manoury_legal_moves = []
            for move, _ in legal_moves:
                move_positions = []
                for position in move:
                    move_positions.append(self.Board.bit_position_to_manoury(position))
                manoury_legal_moves.append(move_positions)
            print(Config._("Legal moves:"))
            print(manoury_legal_moves)

        elif command == "replay" and not self.replaymode:
            print(Config._("\nYou are going to replay an old game"))
            filename = input(Config._("Enter the name of the file: \n"))
            if self.load_historical(filename):
                print(Config._("\nHistorical file loaded successfully."))
                self.replaymode = True
                self.Board.display_board()
            else:
                print(Config._("Failed to load historical file."))

        elif command == "next" and self.replaymode:
            self.next()

        elif command == "previous" and self.replaymode:
            self.previous()

        elif command == "restartfrom" and self.replaymode:
            print(Config._("The game is restarting from this position"))
            self.replaymode = False
            self.redo_stack.clear()
            self.undo_stack.clear()
            self.Board.display_board()

        else:
            print(Config._("Unknown command: %s") % command)

    def is_manoury_format(self, command):
        """
        Use in process_command() function to know if the user input is a move that
            he want to perform

        :param command: string representing the action that the user want to perform
        :type command: str

        :return: True if the command is a Manoury_number-Manouty_number, False otherwise
        :rtype: bool
        """
        import re

        return re.match(r"^\d{2}-\d{2}$", command) is not None

    def handle_error(self, message: str):
        """
        Implementation of error display for console

        :param message: The error message
        :type message: str
        """
        print(
            Config._(
                "\033[91m❌ Error: %s\033[0m you can check the legal moves with the command "
                "'legal_moves'"
            )
            % message
        )

    def handle_history(self):
        """
        Implementation of history display for console

        :param message: The history message
        :type message: str
        """
        print(Config._("Game History:"))
        for move in self.historical:
            print(move)

    def handle_end_game(self, message: str):
        if self.blitz:
            self.current_player.end_timer()
        print(message)
        sys.exit()
