"""Bitboard module for checkers game."""
from .Config import Config

class Bitboard:
    """This class provides methods to create, manipulate and check bitboards."""
    @staticmethod
    def checkers_mask(size: int) -> int:
        """
        Generates a mask for the given board size.
        Where the black squares are represented by 1s and the white squares by 0s.

        :param size: board size (8, 10, 12)
        :type size: int

        :return: The mask representing the black squares.
        :rtype: int
        """
        mask = 0
        for row in range(size):
            for col in range(size):
                if (row + col) % 2 == 1:
                    bit_position = row * size + col
                    mask |= 1 << bit_position

        return mask

    @staticmethod
    def initialize_pawns(size: int, color: str) -> int:
        """
        Initialize the pawns bitboard for the given color.

        :param size: board size (8, 10, 12)
        :type size: int

        :param color: "white" for white pawns, "black" for the black ones.
        :type color: str

        :return: The bitboard representing the pawns of the given color.
        :rtype: int
        """
        pawns = 0
        rows_to_fill = (size / 2) - 1
        for row in range(size):
            for col in range(size):
                if (row + col) % 2 == 1:  # black square
                    bit_position = row * size + col

                    if color == "white" and row < rows_to_fill:  # White Pawns placement
                        Config.logger.debug(    # pylint: disable=logging-not-lazy
                            Config._(
                                "Placing white pawns: row: %s, col: %s, bit_position: %s"
                            )
                            % (str(row), str(col), str(bit_position))
                        )
                        pawns |= 1 << bit_position

                    elif (
                        color == "black" and row >= size - rows_to_fill
                    ):  # Black Pawns placement
                        Config.logger.debug(    # pylint: disable=logging-not-lazy
                            Config._(
                                "Placing black pawns: row: %s, col: %s, bit_position: %s"
                            )
                            % (str(row), str(col), str(bit_position))
                        )
                        pawns |= 1 << bit_position

        return pawns

    @staticmethod
    def is_empty(bitboard: int, position: int) -> bool:
        """
        Checks if the given position in the bitboard is empty.

        :param bitboard: the bitboard you want check
        :type bitboard: int

        :param position: position you want check on the bitboard. 
                         The given position need to be the bit number not the manoury notation.
        :type position: int

        :return: True if the given position is empty false otherwise
        :rtype: bool

        """
        return (bitboard & (1 << position)) == 0

    @staticmethod
    def merge_bitboards(bitboard1: int, bitboard2: int) -> int:
        """
        Merge two given bitboards.

        :param bitboard1: the bitboard you want to merge
        :type bitboard1: int

        :param bitboard2: other bitboard you want to merge
        :type bitboard2: int

        :return: One bitboard containing the two bitboards given merged
        :rtype: int
        """
        return bitboard1 | bitboard2

    @staticmethod
    def add_piece(bitboard: int, position: int) -> int:
        """
        Add a piece to the given position in the bitboard.

        :param bitboard: the bitboard you want to perform the action
        :type bitboard: int

        :param position: position on which you want to add a piece. 
                         The given position need to be the bit number not the manoury notation.
        :type position: int

        :return: The given bitboard edited with piece (1) on the given position
        :rtype: int

        """
        return bitboard | (1 << position)

    @staticmethod
    def remove_piece(bitboard: int, position: int) -> int:
        """
        Removes a piece from the given position in the bitboard.


        :param bitboard: the bitboard you want to perform the action
        :type bitboard: int

        :param position: position on which you want to remove a piece. 
                         The given position need to be the bit number not the manoury notation.
        :type position: int

        :return: The given bitboard edited with empty (0) on the given position
        :rtype: int

        """
        return bitboard & ~(1 << position)

    @staticmethod
    def move_piece(bitboard: int, from_pos: int, to_pos: int) -> int:
        """
        Moves a piece from one position to another.

        :param bitboard: the bitboard you want to perform the action
        :type bitboard: int

        :param from_pos: position where the piece come from. 
                         The given position need to be the bit number not the manoury notation.
        :type position: int

        :param to_pos: position where the piece must go. 
                       The given position need to be the bit number not the manoury notation.
        :type position: int

        :return: New bitboard with an empty (0) on the from position 
                 and a piece (1) on the given position
        :rtype: int
        """
        Config.logger.debug(    # pylint: disable=logging-not-lazy
            Config._("Moving piece from %s to %s") % (str(from_pos), str(to_pos))
        )
        bitboard = Bitboard.remove_piece(bitboard, from_pos)
        bitboard = Bitboard.add_piece(bitboard, to_pos)
        return bitboard

    @staticmethod
    def empty_position(bitboard: int, size: int) -> int:
        """
        Find all empty position on a given bitboard

        :param bitboard: the bitboard you want to check
        :type bitboard: int

        :param size: bitboard size (8, 10, 12)
        :type size: int

        :return: bitboard with the empty positions of the given bitboard.
        :rtype: int
        """
        mask = Bitboard.checkers_mask(size)
        return ~bitboard & mask

    @staticmethod
    def empty_neighbors_in_each_direction(
        bitboard: int,
        directions: dict,
        size: int,
        enemy_bitboard: int,
    ) -> dict:
        """
        Check for two givens bitboard (friend & enemy) 
        if for directions given on the friend board, no neighbors are present

        :param bitboard: the bitboard you want to check
        :type bitboard: int

        :param direction: A dictionary mapping each direction to a binary shift value.
                    - Example : directions = {"NE": 8 - 1, "NW": 8 + 1, "SE": -8 - 1, "SW": -8 + 1} 
                    #8 is the board size
        :type direction: dict[str, int]

        :param size: bitboard size (8, 10, 12)
        :type size: int

        :param enemy_bitboard: the bitboard representing enemy pieces,
        :type enemy_bitboard: int

        :return: A dictionary mapping each direction to a bitboard representing
                 the empty neighbors of the given bitboard in each direction.
        :rtype: dict[str, int]
        """
        Config.logger.debug(Config._("Empty neighbors in each direction"))
        empty_neighbors = {direction: 0 for direction in directions}
        for direction, shift in directions.items():
            for shift_value in shift:
                if shift_value > 0:
                    empty_neighbors[direction] |= (
                        bitboard << shift_value
                    ) & Bitboard.empty_position(
                        Bitboard.merge_bitboards(bitboard, enemy_bitboard), size
                    )
                else:
                    empty_neighbors[direction] |= (
                        bitboard >> -shift_value
                    ) & Bitboard.empty_position(
                        Bitboard.merge_bitboards(bitboard, enemy_bitboard), size
                    )
        return empty_neighbors

    @staticmethod
    def enemy_neighbors_in_each_direction(
        bitboard: int, directions: dict, enemy_bitboard: int, ally_bitboard
    ) -> dict:
        """
        Checks for two given boards (friends and enemies) 
        if for directions given on the friend board, enemies are present

        :param bitboard: the bitboard you want to check
        :type bitboard: int

        :param direction: A dictionary mapping each direction to a binary shift value.
                    - Example : directions = {"NE": 8 - 1, "NW": 8 + 1, "SE": -8 - 1, "SW": -8 + 1}
        :type direction: dict[str, int]

        :param enemy_bitboard: the bitboard representing enemy pieces,
        :type enemy_bitboard: int

        :param ally_bitboard: the bitboard representing ally pieces,
        :type ally_bitboard: int

        :return: A dictionary mapping each direction to a bitboard representing 
                the enemy neighbors of the given bitboard in each direction.
        :rtype: dict[str, int]
        """
        Config.logger.debug(Config._("Enemy neighbors in each direction"))
        enemy_neighbors = {direction: 0 for direction in directions}
        for direction, shift in directions.items():
            for shift_value in shift:
                if shift_value > 0:
                    enemy_neighbors[direction] |= (
                        (bitboard << shift_value) & enemy_bitboard & ~ally_bitboard
                    )
                else:
                    enemy_neighbors[direction] |= (
                        (bitboard >> -shift_value) & enemy_bitboard & ~ally_bitboard
                    )
        return enemy_neighbors

    @staticmethod
    def grid_to_bitboard(grid: list[list[str]], symbol: str, size: int) -> int:
        """
        Converts the given symbol representation of the board to a bitboard.

        :param grid: A 2D list representing the board.
        :type grid: list[list[str]]

        :param symbol: The symbol to convert to a bitboard. "o" for white pawns, 
                    "x" for black pawns, "O" for white queens, "X" for black queens.
        :type symbol: str

        :param size: The size of the board.
        :type size: int

        :return: The bitboard representing the given symbol.
        :rtype: int
        """
        bitboard = 0
        for i in range(size):
            for j in range(size):
                if grid[i][j] == symbol:
                    bit_position = (size - 1 - i) * size + (size - 1 - j)
                    bitboard |= 1 << bit_position
        return bitboard

    @staticmethod
    def get_list_position(bitboard: int, size: int) -> list:
        """
        Get the list of position of the given bitboard

        :param bitboard: the bitboard you want to get the position
        :type bitboard: int

        :return: List of position of the given bitboard
        :rtype: list
        """
        positions = []
        for i in range(size):
            for j in range(size):
                bit_position = i * size + j
                if bitboard & (1 << bit_position) != 0:
                    positions.append(bit_position)
        return positions

    @staticmethod
    def count_bits(bitboard: int) -> int:
        """
        Count the number of bits set to 1 in the given bitboard.

        :param bitboard: the bitboard you want to count the bits
        :type bitboard: int

        :return: The number of bits set to 1 in the given bitboard.
        :rtype: int
        """
        count = 0
        while bitboard:
            count += bitboard & 1
            bitboard >>= 1
        return count
