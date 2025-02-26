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
    
    def copy(self):
        """
        Creates a copy of the current board.
        
        :return: A new instance of Board with the same attributes.
        :rtype: Board
        """
        new_board = Board(self.size)
        new_board.white_pawns = self.white_pawns
        new_board.black_pawns = self.black_pawns
        new_board.white_queens = self.white_queens
        new_board.black_queens = self.black_queens
        return new_board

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

    def is_valid_move(self, player: str, from_pos: int, to_pos: int) -> bool:
        """
        Checks if a move is valid according to the checkers rules.

        :param player: "white" or "black"
        :param from_pos: Start position in bitboard format
        :param to_pos: Target position in bitboard format
        :return: True if the move is valid, False otherwise
        """
        # Ensure the starting position contains a piece belonging to the player
        if player == "white":
            if Bitboard.is_empty(self.white_pawns, from_pos) and Bitboard.is_empty(self.white_queens, from_pos):
                print("Error: The starting position does not contain a white piece.")
                return False
        elif player == "black":
            if Bitboard.is_empty(self.black_pawns, from_pos) and Bitboard.is_empty(self.black_queens, from_pos):
                print("Error: The starting position does not contain a black piece.")
                return False
        else :
            print("Error: Unknown team color")
            return False

        # Ensure the target position is empty
        occupied_positions = self.white_pawns | self.black_pawns | self.white_queens | self.black_queens
        if not Bitboard.is_empty(occupied_positions, to_pos):
            print("Error: The target position is occupied.")
            return False

        # Check if the piece is a queen or a pawn
        is_queen = (player == "white" and not Bitboard.is_empty(self.white_queens, from_pos)) or \
                   (player == "black" and not Bitboard.is_empty(self.black_queens, from_pos))

        if is_queen:
            print("its a queen")
            return self.is_valid_queen_move(player, from_pos, to_pos)
        else:
            print("its a pawn")
            return self.is_valid_pawn_move(player, from_pos, to_pos)
        
    def is_valid_pawn_move(self, player: str, from_pos: int, to_pos: int) -> bool:
        """
        Checks if a pawn's move is valid (diagonal, forward movement, capturing).

        :param player: "white" or "black"
        :param from_pos: Start position in bitboard format
        :param to_pos: Target position in bitboard format
        :return: True if the move is valid, False otherwise
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)
    
        row_diff = row_to - row_from
        col_diff = abs(col_to - col_from)
    
        # Checking diagonal displacement
        if col_diff != abs(row_diff):
            print("Error: Pawns must move diagonally.")
            return False
    
        # Ensure that the pawn moves in the right direction
        if player == "white" and row_diff <= 0:
            print("Error: A white pawn cannot move backward.")
            return False
        if player == "black" and row_diff >= 0:
            print("Error: A black pawn cannot move backward.")
            return False
    
        # Verification of simple movement (without capture)
        if abs(row_diff) == 1:
            return True  # Single movement authorized
    
        # Checking the capture move (jump 2 squares diagonally)
        if abs(row_diff) == 2:
            middle_row = (row_from + row_to) // 2
            middle_col = (col_from + col_to) // 2
            middle_pos = middle_row * self.size + middle_col
    
            enemy_pieces = self.black_pawns | self.black_queens if player == "white" else self.white_pawns | self.white_queens
    
            # Check that an enemy piece is present in the middle
            if not Bitboard.is_empty(enemy_pieces, middle_pos):
                return True  # Valide capture
    
            print("Error: No enemy piece to capture.")
            return False
    
        # If none of the above conditions are met, invalid movement
        print("Error: Invalid move for a pawn.")
        return False


    
    def is_valid_queen_move(self, player: str, from_pos: int, to_pos: int) -> bool:
        """
        Checks if a queen's move is valid (diagonal movement, capturing rules, taking player's color into account).

        :param player: "white" or "black"
        :param from_pos: Start position in bitboard format
        :param to_pos: Target position in bitboard format
        :return: True if the move is valid, False otherwise
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)

        row_diff = abs(row_to - row_from)
        col_diff = abs(col_to - col_from)

        # Check that the movement is diagonal
        if row_diff != col_diff:
            print("Error: Queens must move diagonally.")
            return False

        # Determine the direction of movement
        step_row = 1 if row_to > row_from else -1
        step_col = 1 if col_to > col_from else -1
        current_row, current_col = row_from + step_row, col_from + step_col

        enemy_pieces = self.black_pawns | self.black_queens if player == "white" else self.white_pawns | self.white_queens
        friendly_pieces = self.white_pawns | self.white_queens if player == "white" else self.black_pawns | self.black_queens

        found_enemy = False

        while current_row != row_to and current_col != col_to:
            current_pos = current_row * self.size + current_col

            if not Bitboard.is_empty(self.white_pawns | self.black_pawns | self.white_queens | self.black_queens, current_pos):
                if Bitboard.is_empty(friendly_pieces, current_pos):
                    # An enemy piece is detected on the path
                    if found_enemy:
                        print("Error: A queen cannot jump over multiple pieces.")
                        return False
                    found_enemy = True
                else:
                    print("Error: A queen cannot move through a friendly piece.")
                    return False  # The queen cannot pass over a friendly piece

            current_row += step_row
            current_col += step_col

        # If an enemy was found on the way, capture is mandatory
        if found_enemy:
            return True

        # If no enemy has been found and the square is free, the movement is valid
        return True
    
    def is_valid_capture(self, player: str, from_pos: int, to_pos: int) -> bool:
        """
        Checks if a capture is valid for a pawn or a queen.

        :param player: "white" or "black"
        :param from_pos: Initial position of the part
        :param to_pos: Destination position
        :return: True if the capture is valid, False otherwise
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)

        row_diff = abs(row_to - row_from)
        col_diff = abs(col_to - col_from)

        # Check that the movement is diagonal and two squares for a pawn
        if row_diff == 2 and col_diff == 2:
            middle_row = (row_from + row_to) // 2
            middle_col = (col_from + col_to) // 2
            middle_pos = middle_row * self.size + middle_col

            enemy_pieces = self.black_pawns | self.black_queens if player == "white" else self.white_pawns | self.white_queens

            if not Bitboard.is_empty(enemy_pieces, middle_pos):
                return True

        # Check catches for a queen
        if row_diff == col_diff:  # Diagonal movement
            step_row = 1 if row_to > row_from else -1
            step_col = 1 if col_to > col_from else -1
            current_row, current_col = row_from + step_row, col_from + step_col

            enemy_pieces = self.black_pawns | self.black_queens if player == "white" else self.white_pawns | self.white_queens
            friendly_pieces = self.white_pawns | self.white_queens if player == "white" else self.black_pawns | self.black_queens

            found_enemy = False

            while current_row != row_to and current_col != col_to:
                current_pos = current_row * self.size + current_col

                if not Bitboard.is_empty(self.white_pawns | self.black_pawns | self.white_queens | self.black_queens, current_pos):
                    if Bitboard.is_empty(friendly_pieces, current_pos):
                        # It's an enemy piece
                        if found_enemy:
                            return False  # A Queen can only capture one coin at a time
                        found_enemy = True
                    else:
                        return False  # An obstacle blocks the way

                current_row += step_row
                current_col += step_col

            return found_enemy  # A valid capture if only one piece was found on the path

        return False

    
    def execute_capture(self, player: str, from_pos: int, to_pos: int):
        """
        Effectue une capture et supprime la pièce adverse capturée.

        :param player: "white" or "black"
        :param from_pos: Initial position of the part
        :param to_pos: Destination position
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)

        if abs(row_to - row_from) == 2:  # Capture of a pawn (a single intermediate square)
            middle_row = (row_from + row_to) // 2
            middle_col = (col_from + col_to) // 2
            middle_pos = middle_row * self.size + middle_col
        else:  # Capture of a queen (search for the middle room)
            step_row = 1 if row_to > row_from else -1
            step_col = 1 if col_to > col_from else -1
            current_row, current_col = row_from + step_row, col_from + step_col

            while current_row != row_to and current_col != col_to:
                middle_pos = current_row * self.size + current_col
                if not Bitboard.is_empty(self.black_pawns | self.black_queens | self.white_pawns | self.white_queens, middle_pos):
                    break
                current_row += step_row
                current_col += step_col

        # Delete captured part
        if player == "white":
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, middle_pos)
            self.black_queens = Bitboard.remove_piece(self.black_queens, middle_pos)
        else:
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, middle_pos)
            self.white_queens = Bitboard.remove_piece(self.white_queens, middle_pos)

        # Move the piece
        if player == "white":
            if not Bitboard.is_empty(self.white_pawns, from_pos):
                self.white_pawns = Bitboard.move_piece(self.white_pawns, from_pos, to_pos)
                self.promote_pawn("white", to_pos)
            else:
                self.white_queens = Bitboard.move_piece(self.white_queens, from_pos, to_pos)
        else:
            if not Bitboard.is_empty(self.black_pawns, from_pos):
                self.black_pawns = Bitboard.move_piece(self.black_pawns, from_pos, to_pos)
                self.promote_pawn("black", to_pos)
            else:
                self.black_queens = Bitboard.move_piece(self.black_queens, from_pos, to_pos)

        print(f"Capture taken : {from_pos} -> {to_pos}, piece captured in {middle_pos}")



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
        if self.is_valid_capture(player, from_pos, to_pos):
            self.execute_capture(player, from_pos, to_pos)
        else:
            if player == "white":
                if not Bitboard.is_empty(self.white_pawns, from_pos):
                    self.white_pawns = Bitboard.move_piece(self.white_pawns, from_pos, to_pos)
                    self.promote_pawn("white", to_pos)
                else:
                    self.white_queens = Bitboard.move_piece(self.white_queens, from_pos, to_pos)
            else:
                if not Bitboard.is_empty(self.black_pawns, from_pos):
                    self.black_pawns = Bitboard.move_piece(self.black_pawns, from_pos, to_pos)
                    self.promote_pawn("black", to_pos)
                else:
                    self.black_queens = Bitboard.move_piece(self.black_queens, from_pos, to_pos)
