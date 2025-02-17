from .bitboard import Bitboard

class Board:
    def __init__(self, size=8):
        self.size = size
        self.white_pawns, self.black_pawns, self.white_queens, self.black_queens = self.initialize_board()

    def initialize_board(self):
        """
        Initialize the bitboards whith 0 on empty case and 1 on the case occupied by a piece.    

        :return: 4 bitboards(white pawn/queen and black pawn/quenn) representing the initial state of the game
        :rtype: Bitboard, Bitboard, Bitboard, Bitboard    
        """
        white_queens = 0
        black_queens = 0
        
        white_pawns = Bitboard.initialize_pawns(self.size, "white")
        black_pawns = Bitboard.initialize_pawns(self.size, "black")
        return white_pawns, black_pawns, white_queens, black_queens

    def bitboard_to_grid(self, bitboard: int, symbol: str) -> list:
        """
        Converts a bitboard into a size x size grid with the given symbol for the pieces.

        :param bitboard: the bitboard you want  to convert into grid
        :type bitboard: int

        :param symbol: symbole that you want use to represent piece on the grid
        :type symbol: str

        :return: A list containing '_' on empty case and the symbol given on the case with a piece
        :rtype: list
        """
        binary = format(bitboard, f'0{self.size*self.size}b')  # Converts to binary (size*size bits)
        grid = [[symbol if binary[i * self.size + j] == '1' else "_" for j in range(self.size)] for i in range(self.size)]
        return grid

    def generate_board_display(self):
        """
        Generates an ASCII grid by merging all bitboards. White pawn are reprensting by 'o', whith queen by 'O', black pawn by'x', black queen by 'X'.
        
        :return: a board representing the game with '_' on empty case, 'x' and 'o' for black and white pawn and 'X' and 'O' for black and white queen
        :rtype: Board
        """
        board = [["_" for _ in range(self.size)] for _ in range(self.size)]

        # Generate grids from bitboards
        white_pawns_grid = self.bitboard_to_grid(self.white_pawns, "o")
        black_pawns_grid = self.bitboard_to_grid(self.black_pawns, "x")
        white_queens_grid = self.bitboard_to_grid(self.white_queens, "O")
        black_queens_grid = self.bitboard_to_grid(self.black_queens, "X")

        for i in range(self.size):
            for j in range(self.size):
                if white_pawns_grid[i][j] != "_":
                    board[i][j] = "o"
                elif black_pawns_grid[i][j] != "_":
                    board[i][j] = "x"
                elif white_queens_grid[i][j] != "_":
                    board[i][j] = "O"
                elif black_queens_grid[i][j] != "_":
                    board[i][j] = "X"

        return board

    def display_board(self):
        """
        Displays the current board with coordinates.
        """
        board = self.generate_board_display()
        column_labels = [str(i) if i < 10 else chr(55 + i) for i in range(self.size)]
        print("  " + " ".join(column_labels))  # Display with columns numbers
            
        for idx, row in enumerate(board):
            number = idx
            if idx == 10:
                number = "A"
            if idx == 11:
                number = "B"
            print(f"{number} " + " ".join(row))  # Display with row numbers
        print()

    def is_legal_move(self, player: str, from_pos: int, to_pos: int) -> bool:
        """
        Checks if a move is legal:
        - The starting position must contain a piece of the player.
        - The target position must be empty.
        - The move must be forward (pawns cannot move backwards).
        - The move must be diagonal.


        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param from_pos: position where the piece come from. The given position need to be the bit number not the manoury notation.
        :type from_pos: int

        :param to_pos: position where the piece need to go. The given position need to be the bit number not the manoury notation.
        :type to_pos: int

        :return: True if the move is legal, false otherwise
        :rtype: bool
        """

        # Verify that the positions are within the board
        if(from_pos < 0 or from_pos >= self.size*self.size or to_pos < 0 or to_pos >= self.size*self.size):
            return False

        row_from = from_pos // self.size
        col_from = from_pos % self.size
        row_to = to_pos // self.size
        col_to = to_pos % self.size

        # Verify that the source position contains a valid piece
        if player == "white":
            if Bitboard.is_empty(self.white_pawns, from_pos):  # No white pawn at from_pos
                return False
            if row_to <= row_from:  # White pawns must move downward
                return False
        elif player == "black":
            if Bitboard.is_empty(self.black_pawns, from_pos):  # No black pawn at from_pos
                return False
            if row_to >= row_from:  # Black pawns must move upward
                return False
        else:
            return False  # Invalid player

        # Ensure the destination is empty
        full_board = Bitboard.merge_bitboards(self.white_pawns, self.black_pawns)
        full_board = Bitboard.merge_bitboards(full_board, self.white_queens)
        full_board = Bitboard.merge_bitboards(full_board, self.black_queens)
        if (not Bitboard.is_empty(full_board, to_pos)):
            return False  # The target position is occupied

        # Ensure the move is diagonal (column difference must be 1)
        if abs(col_to - col_from) != 1:
            return False

        return True

    def promote_pawn(self, player: str, pos: int):
        """
        Promotes a pawn to a queen if it reaches the last row.

        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param pos: position where the piece need to go. The given position need to be the bit number not the manoury notation.
        :type pos: int

        :return: True if the pawn is promote, False otherwise
        :rtype: bool
        """
        row = pos // self.size  # Get row index

        if player == "white" and row == self.size - 1:  # White reaches last row
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, pos)
            self.white_queens = Bitboard.add_piece(self.white_queens, pos)
            print(f"White pawn at position {pos} is promoted to a queen!")
            return True
        elif player == "black" and row == 0:  # Black reaches first row
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, pos)
            self.black_queens = Bitboard.add_piece(self.black_queens, pos)
            print(f"Black pawn at position {pos} is promoted to a queen!")
            return True
        
        return False

    def make_move(self, player: str, from_pos: int, to_pos: int):
        """
        Moves a piece from one position to another if the move is legal.

        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param from_pos: position where the piece come from. The given position need to be the bit number not the manoury notation.
        :type from_pos: int

        :param to_pos: position where the piece need to go. The given position need to be the bit number not the manoury notation.
        :type to_pos: int
        """
        #TODO: ra rajouter dans la classe GAME (player)
        #if not self.is_legal_move(player, from_pos, to_pos):
        #    print("Illegal move")
        #    return

        if from_pos == None or to_pos == None :
            return 

        if player == "white":
            self.white_pawns = Bitboard.move_piece(self.white_pawns, from_pos, to_pos)
            self.promote_pawn("white", to_pos) #if true, call the function to promote the pawn
        elif player == "black":
            self.black_pawns = Bitboard.move_piece(self.black_pawns, from_pos, to_pos)
            self.promote_pawn("black", to_pos) #if true, call the function to promote the pawn
        else:
            print("Invalid player")
