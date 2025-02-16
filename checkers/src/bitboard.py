from .Config import Config

class Bitboard:
    def checkers_mask(size: int) -> int:
        """
        Generates a mask for the given board size.
        Where the black squares are represented by 1s and the white squares by 0s.

        Args:
        - size (int): Board Size (8, 10, 12).

        Returns:
        - int: The mask representing the black squares.
        """
        mask = 0
        for row in range(size):
            for col in range(size):
                if (row + col) % 2 == 1:
                    bit_position = row * size + col
                    mask |= (1 << bit_position)  

        return mask

    def initialize_pawns(size: int, color: str) -> int:
        """
        Initialize the pawns bitboard for the given color.
        
        Args:
        - size (int): Board Size (8, 10, 12).
        - color (str): "white" for white pawns, "black" for the black ones.
        
        Returns:
        - int: The bitboard representing the pawns of the given color.
        """
        pawns = 0
        rows_to_fill = (size / 2) - 1
        for row in range(size):
            for col in range(size):
                if (row + col) % 2 == 1:  # black square
                    bit_position = row * size + col
                    
                    if color == "white" and row < rows_to_fill:  # White Pawns placement
                        if(Config.verbose):
                            print(f"Verbose: white paws placed: row: {row}, col: {col}, bit_position: {bit_position}")
                        pawns |= (1 << bit_position)
                    
                    elif color == "black" and row >= size - rows_to_fill:  # Black Pawns placement
                        if(Config.verbose):
                            print(f"Verbose: black paws placed: row: {row}, col: {col}, bit_position: {bit_position}")
                        pawns |= (1 << bit_position)

        return pawns

    def is_empty(bitboard: int, position: int) -> bool:
        """
        Checks if the given position in the bitboard is empty.
        """
        return (bitboard & (1 << position)) == 0

    def merge_bitboards(bitboard1: int, bitboard2: int) -> int:
        """
        Merge two bitboards. 
        """
        return bitboard1 | bitboard2

    def add_piece(bitboard: int, position: int) -> int:
        """
        Adds a piece to the given position in the bitboard.
        """
        return bitboard | (1 << position)

    def remove_piece(bitboard: int, position: int) -> int:
        """
        Removes a piece from the given position in the bitboard.
        """
        return bitboard & ~(1 << position)

    def move_piece(bitboard: int, from_pos: int, to_pos: int) -> int:
        """
        Moves a piece from one position to another.
        """
        if(Config.debug):
            print(f"Debug: Moving piece from {from_pos} to {to_pos}")
        
        bitboard = Bitboard.remove_piece(bitboard, from_pos)
        bitboard = Bitboard.add_piece(bitboard, to_pos)
        return bitboard


    def empty_position(bitboard: int, size: int) -> int:
        """
        Returns the empty positions of the given bitboard.
        """
        mask = Bitboard.checkers_mask(size)
        return ~bitboard & mask

    def empty_neighbors_in_each_direction(bitboard: int, directions: dict, size: int, enemy_bitboard: int) -> int:
        """
        Returns the empty neighbors of the given bitboard in each direction.
        """
        if(Config.debug):
            print(f"Debug: Empty neighbors in each direction")
        empty_neighbors = {direction: 0 for direction in directions}
        for direction, shift in directions.items():
            if shift > 0:
                empty_neighbors[direction] = (bitboard << shift) & Bitboard.empty_position(Bitboard.merge_bitboards(bitboard, enemy_bitboard), size)
            else:
                empty_neighbors[direction] = (bitboard >> -shift) & Bitboard.empty_position(Bitboard.merge_bitboards(bitboard, enemy_bitboard), size)
        return empty_neighbors

    def enemy_neighbors_in_each_direction(bitboard: int, directions: dict, enemy_bitboard: int) -> int:
        """
        Returns the enemy neighbors of the given bitboard in each direction.
        """
        enemy_neighbors = {direction: 0 for direction in directions}
        for direction, shift in directions.items():
            if shift > 0:
                enemy_neighbors[direction] = (bitboard << shift) & enemy_bitboard
            else:
                enemy_neighbors[direction] = (bitboard >> -shift) & enemy_bitboard
        return enemy_neighbors

    def grid_to_bitboard(grid: list[list[str]], symbol: str, size: int) -> int:
        """
        Converts the given symbol representation of the board to a bitboard.

        :param grid: A 2D list representing the board.
        :type grid: list[list[str]]

        :param symbol: The symbol to convert to a bitboard. "o" for white pawns, "x" for black pawns, "O" for white queens, "X" for black queens.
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
                    bitboard |= (1 << bit_position)
        return bitboard