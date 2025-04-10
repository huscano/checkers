"""Game class for Checkers Game"""
from abc import abstractmethod
import os
from .bitboard import Bitboard
from .Board import Board
from .Player import Player
from .AIPlayer import AIPlayer
from .Config import Config
from .File import File


class Game:
    """Game class for Checkers Game
    This class handles the game logic, including player moves, game state,
    and game rules. It also provides methods for saving and loading game states."""

    def __init__(
        self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str
    ):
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
        if blitz_mode:
            player_timer = timer
        else:
            player_timer = None

        self.ai_mode = ai_mode
        if ai_mode:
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

        if self.blitz:
            self.Player1.set_on_time_up_callback(self.on_player_time_up)
            self.Player2.set_on_time_up_callback(self.on_player_time_up)

        # History of the game (moves played)
        self.historical = []
        self.current_player = (
            self.Player1 if self.Player1.color == "white" else self.Player2
        )
        self.contest = False

        self.game_state = {
            "current_player": None,
            "time_J1": None,
            "time_J2": None,
            "bitboard_white_pawn": None,
            "bitboard_black_pawn": None,
            "bitboard_white_queen": None,
            "bitboard_black_queen": None,
            "historical": [],
        }

        # Stack for undo and redo moves
        self.undo_stack = []
        self.redo_stack = []

        self.count_insufficient_material_rule_1 = 0

        self.current_historical_position = 0

        self.end_message = ""
        self.game_states = []
        self.board_states = []
        self.move_history = []

    def on_player_time_up(self, player):
        """
        Méthode appelée dès qu'un joueur n'a plus de temps.
        On déclenche la fin de partie immédiate.
        """
        # On arrête le timer de l'autre joueur
        if self.Player1 == player:
            self.Player2.end_timer()
        else:
            self.Player1.end_timer()

        # On appelle handle_end_game avec un message
        self.handle_end_game(
            Config._("Player %s Loose because the timer ended") % player.color
        )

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
        player = self.current_player.color

        legal_moves = self.Board.legal_moves(player)
        for move, captured_pieces in legal_moves:
            if move[0] == from_pos and move[-1] == to_pos:
                self.moves_into_turns(move[0], move[-1])
                self.Board.multiple_move(player, move, captured_pieces)
                self.switch_player()
                return True

        self.handle_error(Config._("Invalid move"))
        return False

    def add_game_state(
        self,
        cur_player: str,
        bitboard_white_pawn: int,
        bitboard_black_pawn: int,
        bitboard_white_queen: int,
        bitboard_black_queen: int,
        historical: list,
        time_j1=None,
        time_j2=None,
    ):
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
        self.game_state["time_J1"] = time_j1
        self.game_state["time_J2"] = time_j2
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
        print("Blitz mode :", self.blitz)
        print("Player 1 :")
        self.Player1.print_player_info()
        print("Player 2 :")
        self.Player2.print_player_info()
        print("Ai mode :", self.ai_mode)
        print("\nBoard :")
        self.Board.display_board()

    def save_game(self, filename: str, save_historical: bool):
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
            "Board": self.Board.generate_board_display(),
        }

        # Save the game
        File.write_save_file(filename, game_data)

    @staticmethod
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
        game = game_class(
            size,
            game_data["Blitz_mode"],
            None,
            game_data["AI_mode"],
            game_data["AI_color"],
        )

        # Set the timers if the game is in blitz mode
        if game.blitz:
            game.Player1.timer = game_data["Player1"]
            game.Player2.timer = game_data["Player2"]

        game.Board.white_pawns = Bitboard.grid_to_bitboard(
            game_data["Board"], "o", size
        )
        game.Board.black_pawns = Bitboard.grid_to_bitboard(
            game_data["Board"], "x", size
        )
        game.Board.white_queens = Bitboard.grid_to_bitboard(
            game_data["Board"], "O", size
        )
        game.Board.black_queens = Bitboard.grid_to_bitboard(
            game_data["Board"], "X", size
        )

        bitboard_white = Bitboard.merge_bitboards(
            game.Board.white_pawns, game.Board.white_queens
        )
        bitboard_black = Bitboard.merge_bitboards(
            game.Board.black_pawns, game.Board.black_queens
        )
        if bitboard_white == 0 or bitboard_black == 0:
            raise ValueError("No pieces on the board for one of the players")
        bitboard = Bitboard.merge_bitboards(bitboard_white, bitboard_black)
        if Bitboard.count_bits(bitboard) != Bitboard.count_bits(
            bitboard & Bitboard.checkers_mask(size)
        ):
            raise ValueError("Some pieces are on white squares")

        # Load the current player
        game.current_player = (
            game.Player1
            if game_data["current_player"] == game.Player1.color
            else game.Player2
        )
        return game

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

        game_data = {"historical": self.historical}
        File.write_save_history(filename, game_data)

    def moves_into_turns(self, from_pos: int, to_pos: int):
        """
        Regroup moves into turns (two moves per entry in the history)

        :param move_record: The formated move.
        :type move_record: str
        """

        # Save the current state to the undo stack
        self.undo_stack.append(self.save_state())
        self.redo_stack.clear()

        # Convert positions to Manoury notation (for the history)
        manoury_from = self.Board.bit_position_to_manoury(from_pos)
        manoury_to = self.Board.bit_position_to_manoury(to_pos)

        if manoury_from == -1 or manoury_to == -1:
            print(Config._("Invalid move: Manoury conversion failed."))
            return False

        # Format the move
        player_color = "W" if self.current_player.color == "white" else "B"
        move_record = f"{player_color} {manoury_from}-{manoury_to}"

        if len(self.historical) == 0 or self.historical[-1].count(" ") >= 3:
            # New tour
            tour_number = len(self.historical) + 1
            self.historical.append(f"{tour_number}. {move_record}")
        else:
            # Add the black player's move to the same turn
            self.historical[-1] += f" {move_record}"

        return True

    def save_state(self):
        """
        Save the current state of the game.
        This method captures the current state of the game, including the current player,
        board configuration, historical moves, game state, and other relevant data,
        and returns it as a dictionary.
        :return: A dictionary representing the current state of the game.
        :rtype: dict
        """
        return {
            "current_player": self.current_player,
            "Board": self.Board.copy(),
            "historical": self.historical.copy(),
            "game_state": self.game_state.copy(),
            "board_states": self.board_states.copy()
            if hasattr(self, "board_states")
            else [],
            "move_history": self.move_history.copy()
            if hasattr(self, "move_history")
            else [],
            "unsificient_material_rule_1": self.count_insufficient_material_rule_1
            if hasattr(self, "count_insufficient_material_rule_1")
            else 0,
        }

    def restore_state(self, state):
        """
        Restore the game state from a saved state.
        This method takes a dictionary representing a previously saved state of the game
        and restores the current game state to match that saved state.
        :param state: A dictionary representing the saved state of the game.
        :type state: dict
        """
        self.current_player = state["current_player"]
        self.Board = state["Board"]
        self.historical = state["historical"]
        self.game_state = state["game_state"]
        self.board_states = state["board_states"]
        self.move_history = state["move_history"]
        self.count_insufficient_material_rule_1 = state["unsificient_material_rule_1"]

    def undo(self):
        """
        Undo the last move by restoring the previous game state.
        :return: True if the undo was successful, False otherwise.
        :rtype: bool
        """
        if not self.undo_stack:
            # print(Config._("No moves to undo"))
            return False

        # Save the current state to the redo stack
        self.redo_stack.append(self.save_state())

        # Restore the previous state from the undo stack
        previous_state = self.undo_stack.pop()
        self.restore_state(previous_state)
        return True

    def redo(self):
        """
        Redo the last undone move by restoring the next game state.
        :return: True if the redo was successful, False otherwise.
        :rtype: bool
        """
        if not self.redo_stack:
            print(Config._("No moves to redo"))
            return False

        # Save the current state to the undo stack
        self.undo_stack.append(self.save_state())

        # Restore the next state from the redo stack
        next_state = self.redo_stack.pop()
        self.restore_state(next_state)
        return True

    @abstractmethod
    def handle_error(self, message: str):
        """
        Abstract method that must be implemented by child classes to display errors

        :param message: The error message to display
        :type message: str
        """

    @abstractmethod
    def handle_history(self, message: str):
        """
        Abstract method that must be implemented by child classes to display history
        """

    @abstractmethod
    def handle_end_game(self, message: str):
        """
        Abstract method that must be implemented by child classes to display history
        """

    def switch_player(self):
        """
        Switch the current player and manage timers if in blitz mode.

        End the timer of the current player and switch to the other player and start his own timer.
        """
        last_player = self.current_player
        self.current_player = (
            self.Player1 if self.current_player == self.Player2 else self.Player2
        )
        if self.blitz:
            last_player.end_timer()
            self.current_player.start_timer()

    ### --> END GAME RULES <-- ###
    # Fin gain/perte si :
    #   - abandon -> resign/restart dans process_command
    #   - peut plus bouger -> no_more_moves
    #   - plus de pion -> no_more_pieces
    #   - Plus de temps si blitz mode -> no_more_time
    # Fin egal si :
    #   - 3 fois la meme position -> threefold_repetition
    #   - 25 coup sans prise/déplacement pion -> twenty_five_move_rule
    #   - 3 pièce(dont au moins une dame) contre 1 dame -> insufficient_material_rule_1
    #   - 2 dame contre 1 ou 1 dame contre 1 -> insufficient_material_rule_2
    def check_end_game(self):
        """ "
        Check if the game is finished and display the result

        :return: True if the game is finished, False otherwise
        :rtype: draw, white or black
        """
        self.end_message = ""
        if self.no_more_pieces():
            self.end_message = (
                Config._("Player %s win") % self.current_player.opponent_color()
            )
            return self.current_player.opponent_color()

        if self.no_more_moves():
            self.end_message = (
                Config._("Player %s win") % self.current_player.opponent_color()
            )
            return self.current_player.opponent_color()

        if self.threefold_repetition():
            self.end_message = Config._("Draw by threefold repetition rule")
            return "draw"

        if self.twenty_five_move_rule():
            self.end_message = Config._("Draw by fifty-move rule")
            return "draw"

        if self.insufficient_material_rule_1():
            self.end_message = Config._("Draw by insufficient material first rule")
            return "draw"

        if self.insufficient_material_rule_2():
            self.end_message = Config._("Draw by insufficient material second rule")
            return "draw"

        # ONLY BLITZ MODE
        if self.no_more_time() == 1:
            cur_color_player = self.Player1.color
            self.handle_end_game(
                Config._("Player %s Loose because the timer ended") % cur_color_player
            )
            return cur_color_player

        if self.no_more_time() == 2:
            cur_color_player = self.Player2.color
            self.handle_end_game(
                Config._("Player %s Loose because the timer ended") % cur_color_player
            )
            return cur_color_player
        return None

    def no_more_moves(self):
        """
        Check if the current player has no more moves possible

        :return: True if the current player has no more moves possible, False otherwise
        :rtype: bool
        """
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
            self.Board.black_queens,
        )

        # creer liste board_states si inexistante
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
            self.Board.black_queens,
        )

        # creer liste boamove_history si inexistante
        if not hasattr(self, "move_history"):
            self.move_history = []

        self.move_history.append(current_state)

        if len(self.move_history) > 26:
            self.move_history.pop(0)

        if len(self.move_history) == 26:
            for i in range(1, len(self.move_history)):
                if (
                    # verif pions bougent pas
                    (
                        self.move_history[i][0] != self.move_history[i - 1][0]
                        or self.move_history[i][1] != self.move_history[i - 1][1]
                    )
                    and (
                        # verif pas de capture
                        self.Board.bit_count(self.move_history[i][0])
                        != self.Board.bit_count(self.move_history[i - 1][0])
                        or self.Board.bit_count(self.move_history[i][1])
                        != self.Board.bit_count(self.move_history[i - 1][1])
                        or self.Board.bit_count(self.move_history[i][2])
                        != self.Board.bit_count(self.move_history[i - 1][2])
                        or self.Board.bit_count(self.move_history[i][3])
                        != self.Board.bit_count(self.move_history[i - 1][3])
                    )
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
                (
                    self.Board.bit_count(self.Board.black_pawns) == 0
                    and self.Board.bit_count(self.Board.black_queens) == 3
                )
                or (
                    self.Board.bit_count(self.Board.black_pawns) == 1
                    and self.Board.bit_count(self.Board.black_queens) == 2
                )
                or (
                    self.Board.bit_count(self.Board.black_pawns) == 2
                    and self.Board.bit_count(self.Board.black_queens) == 1
                )
            ) and (
                self.Board.bit_count(self.Board.white_pawns) == 0
                and self.Board.bit_count(self.Board.white_queens) == 1
            ):
                self.count_insufficient_material_rule_1 += 1

            if self.count_insufficient_material_rule_1 >= 16:
                return True

        elif self.current_player.color == "black":
            if (
                (
                    self.Board.bit_count(self.Board.white_pawns) == 0
                    and self.Board.bit_count(self.Board.white_queens) == 3
                )
                or (
                    self.Board.bit_count(self.Board.white_pawns) == 1
                    and self.Board.bit_count(self.Board.white_queens) == 2
                )
                or (
                    self.Board.bit_count(self.Board.white_pawns) == 2
                    and self.Board.bit_count(self.Board.white_queens) == 1
                )
            ) and (
                self.Board.bit_count(self.Board.black_pawns) == 0
                and self.Board.bit_count(self.Board.black_queens) == 1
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
                (
                    self.Board.bit_count(self.Board.black_pawns) == 0
                    and self.Board.bit_count(self.Board.black_queens) == 2
                )
                or (
                    self.Board.bit_count(self.Board.black_pawns) == 0
                    and self.Board.bit_count(self.Board.black_queens) == 1
                )
            ) and (
                self.Board.bit_count(self.Board.white_pawns) == 0
                and self.Board.bit_count(self.Board.white_queens) == 1
            ):
                return True

        elif self.current_player.color == "black":
            if (
                (
                    self.Board.bit_count(self.Board.white_pawns) == 0
                    and self.Board.bit_count(self.Board.white_queens) == 2
                )
                or (
                    self.Board.bit_count(self.Board.white_pawns) == 0
                    and self.Board.bit_count(self.Board.white_queens) == 1
                )
            ) and (
                self.Board.bit_count(self.Board.black_pawns) == 0
                and self.Board.bit_count(self.Board.black_queens) == 1
            ):
                return True

        return False

    def no_more_time(self):
        """
        Check if the timer has ended

        :return: True if the timer has ended, False otherwise
        :rtype: bool
        """
        if self.blitz:
            if self.Player1.timer <= 0:
                return 1
            if self.Player2.timer <= 0:
                return 2
        return 0

    def load_historical(self, filename: str) -> bool:
        """
        Load a historical file and store the game states for navigation.

        :param filename: The name of the historical file to load.
        :type filename: str

        :return: True if the historical file was loaded successfully, False otherwise.
        :rtype: bool
        """
        filename = "saves/" + filename + ".txt"
        if not os.path.exists(filename):
            print(Config._("Error: File %s does not exist.") % filename)
            return False

        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()

        historical_moves = []
        for line in lines:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split(".")
            if len(parts) > 1:
                moves = parts[1].strip()
                historical_moves.append(moves)

        self.historical = []
        self.game_states = []

        for turn in historical_moves:
            moves = turn.split(" ")
            for i in range(len(moves)):
                if moves[i] in ["W", "B"] and i + 1 < len(moves):
                    positions = moves[i + 1]
                    from_pos, to_pos = map(int, positions.split("-"))
                    self.game_states.append(self.save_state())
                    self.player_move(
                        self.Board.manoury_to_bit_position(from_pos),
                        self.Board.manoury_to_bit_position(to_pos),
                    )

        self.current_historical_position = len(self.game_states) - 1

        return True

    def previous(self):
        """
        Display the previous game state.

        :return: None
        """
        if self.current_historical_position > 0:
            self.current_historical_position -= 1
            self.restore_state(self.game_states[self.current_historical_position])
            self.Board.display_board()
        else:
            print(Config._("Already at the first move."))

    def next(self):
        """
        Display the next game state.

        :return: None
        """
        if self.current_historical_position < len(self.game_states) - 1:
            self.current_historical_position += 1
            self.restore_state(self.game_states[self.current_historical_position])
            self.Board.display_board()
        else:
            print(Config._("Already at the last move."))
