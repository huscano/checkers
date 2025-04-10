"""File Management module."""
import sys

from .AIPlayer import AIPlayer
from .Config import Config


class File:
    """File management class.
    This class provides methods to read and write game data to and from save files."""

    HEADER = "# Save File"
    HEADER_HISTORY = "# Save File History"
    BLITZ_MODE = "# Blitz mode"
    AI_MODE = "# AI mode"
    BOARD_START = "Board :"
    BOARD_END = "# End of Board"
    VALID_AI_COLORS = {"W", "B", "A"}
    VALID_BOARD_CHARS = {"_", "x", "X", "o", "O"}
    VALID_SIZES = {8, 10, 12}
    VALID_COLORS = {"white", "black"}

    @staticmethod
    def write_save_file(filename: str, game_data: dict) -> None:
        """Write the game data from a save file.

        :param filename: filename to write the game data to
        :type filename: str
        :param game_data: game data to write to the file
        :type game_data: dict
        """
        with open(filename, "w", encoding="utf-8") as file:
            file.write(f"{File.HEADER}\n")
            file.write(f"{game_data['current_player']} # Current player\n")

            if game_data["Blitz_mode"]:
                # Saves Blitz mode data
                file.write(f"{File.BLITZ_MODE}\n")
                file.write(f"{game_data['Player1'].timer} # Timer of Player1\n")
                file.write(f"{game_data['Player2'].timer} # Timer of Player2\n")

            if game_data["AI_mode"]:
                # Saves AI mode data
                file.write(f"{File.AI_MODE}\n")
                if isinstance(game_data["Player1"], AIPlayer) and not isinstance(
                    game_data["Player2"], AIPlayer
                ):
                    ai_color = "W"
                elif not isinstance(game_data["Player1"], AIPlayer) and isinstance(
                    game_data["Player2"], AIPlayer
                ):
                    ai_color = "B"
                else:
                    ai_color = "A"
                file.write(f"{ai_color} # AI color\n")
            # Saves the board
            file.write(f"{File.BOARD_START}\n")
            for row in game_data["Board"]:
                file.write(" ".join(row) + "\n")
            file.write(f"{File.BOARD_END}\n")

            file.close()

    @staticmethod
    def read_save_file(filename: str) -> dict:
        """
        Read the game data from a save file.
        :param filename: the name of the file to read the game data from
        :type filename: str
        :return: the data of the game read from the file
        :rtype: dict
        """
        game_data = {
            "current_player": None,
            "Blitz_mode": False,
            "Player1": None,
            "Player2": None,
            "AI_mode": False,
            "AI_color": None,
            "Board": [],
        }
        with open(filename, "r", encoding="utf-8") as file:
            # Get the lines of the file
            lines = [line.strip() for line in file]

        if not File.valid_save_format(lines):
            game_data = None
        else:
            game_data["current_player"] = lines[1].split(" ")[0]
            index = 2
            while lines[index] != File.BOARD_START:
                if lines[index] == File.BLITZ_MODE:
                    game_data["Blitz_mode"] = True
                    game_data["Player1"] = float(lines[index + 1].split(" ")[0])
                    game_data["Player2"] = float(lines[index + 2].split(" ")[0])
                    index += 3
                elif lines[index] == File.AI_MODE:
                    game_data["AI_mode"] = True
                    game_data["AI_color"] = lines[index + 1].split(" ")[0]
                    index += 2
            game_data["Board"] = [line.split(" ") for line in lines[index + 1 : -1]]
        return game_data

    @staticmethod
    def valid_save_format(lines: list[str]) -> bool:
        """
        Check if the save file format is valid.
        :param lines: the lines of the save file
        :type lines: list[str]
        :return: True if the format is valid, False otherwise
        :rtype: bool
        """
        if len(lines) < 12:
            print(Config._("Error: File is too short."), file=sys.stderr)
            return False
        if lines[0] != File.HEADER:
            print(
                Config._("Error: Save File must start with '# Save File'."),
                file=sys.stderr,
            )
            return False
        if lines[1].split(" ")[0] not in File.VALID_COLORS:
            print(
                Config._("Error: Invalid current player color in line 2."),
                file=sys.stderr,
            )
            return False

        index = 2
        while lines[index] != File.BOARD_START:
            if lines[index] == File.BLITZ_MODE:
                try:
                    timer1, timer2 = float(lines[index + 1].split(" ")[0]), float(
                        lines[index + 2].split(" ")[0]
                    )
                except ValueError:
                    print(
                        Config._(
                            "Error: Timers must be integers or float at lines %s and %s."
                        )
                        % (str(index + 2), str(index + 3)),
                        file=sys.stderr,
                    )
                    return False
                if timer1 <= 0 or timer2 <= 0:
                    print(
                        Config._(
                            "Error: Timers must be greater than 0 at lines %s and %s."
                        )
                        % (str(index + 2), str(index + 3)),
                        file=sys.stderr,
                    )
                    return False
                index += 3
            elif lines[index] == File.AI_MODE:
                if lines[index + 1].split(" ")[0] not in File.VALID_AI_COLORS:
                    print(
                        Config._("Error: Invalid AI color at line %s.")
                        % (str(index + 2)),
                        file=sys.stderr,
                    )
                    return False
                index += 2
            else:
                print(
                    Config._("Error: Unexpected section/line at line %s.")
                    % (str(index + 1)),
                    file=sys.stderr,
                )
                return False

        board_start = index + 1
        board_end = lines.index(File.BOARD_END, board_start)
        board = lines[board_start:board_end]

        if len(board) not in File.VALID_SIZES:
            print(
                Config._("Error: Invalid board size %s x %s at lines %s - %s.")
                % (
                    str(len(board)),
                    str(len(board)),
                    str(board_start + 1),
                    str(board_end),
                ),
                file=sys.stderr,
            )
            return False
        if any(len(row.split(" ")) != len(board) for row in board):
            print(
                Config._("Error: Inconsistent board row sizes at lines %s - %s.")
                % (str(board_start + 1), str(board_end)),
                file=sys.stderr,
            )
            return False
        if any(
            any(cell not in File.VALID_BOARD_CHARS for cell in row.split(" "))
            for row in board
        ):
            print(
                Config._("Error: Invalid character in board at lines %s - %s.")
                % (str(board_start + 1), str(board_end)),
                file=sys.stderr,
            )
            return False
        return True

    @staticmethod
    def write_save_history(filename: str, game_data: dict) -> None:
        """Write the historical data from a save file.

        :param filename: filename to write the historical data to
        :type filename: str
        :param game_data: game data to write to the file
        :type game_data: dict
        """
        with open(filename, "w", encoding="utf-8") as file:
            file.write(f"{File.HEADER_HISTORY}\n")

            # Save historical
            file.write("# Historical\n")
            for move in game_data["historical"]:
                file.write(move + "\n")

            file.close()

    @staticmethod
    def read_save_history(filename: str) -> list:
        """
        Read the historical data from a save file.

        :param filename: the name of the file to read the historical data from
        :type filename: str

        :return: the historical data of the game read from the file
        :rtype: list
        """
        historical = []
        with open(filename, "r", encoding="utf-8") as file:
            # Get the lines of the file
            lines = [line.strip() for line in file]

        if not File.valid_history_format(lines):
            return None

        historical = lines[2:]
        return historical

    @staticmethod
    def valid_history_format(lines: list[str]) -> bool:
        """
        Check if the historical file format is valid.

        :param lines: the lines of the historical file
        :type lines: list[str]

        :return: True if the format is valid, False otherwise
        :rtype: bool
        """
        if len(lines) < 3:
            print(Config._("Error: File is too short."), file=sys.stderr)
            return False
        if lines[0] != File.HEADER_HISTORY:
            print(
                Config._("Error: Save File must start with '# Save File'."),
                file=sys.stderr,
            )
            return False
        if lines[1] != "# Historical":
            print(
                "Error: Historical data must start with '# Historical'.",
                file=sys.stderr,
            )
            return False
        if any(len(line.split(" ")) != 5 for line in lines[2:]):
            print(
                Config._("Error: Invalid move format in historical data."),
                file=sys.stderr,
            )
            return False
        return True
