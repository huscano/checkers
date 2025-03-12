from .bitboard import Bitboard
import copy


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

    # new factored version
    def is_valid_move(self, player: str, from_pos: int, to_pos: int, silent=False) -> bool:
        """
        Checks if a move is valid according to checkers rules.

        :param player: "white" or "black"
        :param from_pos: Start position
        :param to_pos: Arrival position
        :param silent: If True, do not display error messages
        :return: True if the move is valid, False otherwise
        """
        # differentiate between friend and enemy 
        ally_pawns, ally_queens, enemy_pieces = (
            (self.white_pawns, self.white_queens, self.black_pawns | self.black_queens)
            if player == "white" else
            (self.black_pawns, self.black_queens, self.white_pawns | self.white_queens)
        )

        if Bitboard.is_empty(ally_pawns | ally_queens, from_pos):
            if not silent:
                print(f"Error: The starting position does not contain a {player} piece.")
            return False
        
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)
        row_diff, col_diff = row_to - row_from, abs(col_to - col_from)

        # Check that to_pos is within limits
        if to_pos < 0 or to_pos >= self.size * self.size:
            if not silent :
                print("Error: The target position is out of bounds.")
            return False

        # Check that the target position is empty
        occupied_positions = self.white_pawns | self.black_pawns | self.white_queens | self.black_queens
        if not Bitboard.is_empty(occupied_positions, to_pos):
            if not silent:
                print("Error: The target position is occupied.")
            return False

        # Check if it is a pawn or a queen
        is_queen = not Bitboard.is_empty(ally_queens, from_pos)

        # Check diagonal movement
        if col_diff != abs(row_diff):
            if not silent :
                print(f"Error: {'Queens' if is_queen else 'Pawns'} must move diagonally.")
            return False

        # Pawn Case
        if not is_queen:
            if abs(row_diff) == 1:
                # Check if the pawn does not move back except in capture
                if (player == "white" and row_diff < 0) or (player == "black" and row_diff > 0):
                    if not silent:
                        print(f"Error: A {player} pawn cannot move backward without capturing.")
                return True

            if abs(row_diff) == 2:
                middle_pos = ((row_from + row_to) // 2) * self.size + (col_from + col_to) // 2
                if Bitboard.is_empty(enemy_pieces, middle_pos):
                    if not silent:
                        print("Error: No enemy piece to capture.")
                    return False
                return True

            if not silent:
                print("Error: Invalid move for a pawn.")
            return False

        # Queen case
        step_row, step_col = (1 if row_to > row_from else -1), (1 if col_to > col_from else -1)
        current_row, current_col = row_from + step_row, col_from + step_col

        found_enemy = False
        while current_row != row_to and current_col != col_to:
            current_pos = current_row * self.size + current_col
            if not Bitboard.is_empty(occupied_positions, current_pos):
                if Bitboard.is_empty(enemy_pieces, current_pos):
                    if not silent:
                        print("Error: A queen cannot move through a friendly piece.")
                    return False
                if found_enemy:
                    if not silent:
                        print("Error: A queen cannot jump over multiple pieces.")
                    return False
                found_enemy = True
            current_row += step_row
            current_col += step_col

        return True
    
    # new factored version
    def all_valid_moves(self, player: str, from_pos: int) -> list:
        """
        Returns all valid moves (simple and captures) for a given pawn in Manoury notation.

        :param player: "white" or "black"
        :param from_pos: Position of the pawn/queen in bitboard
        :return: List of valid positions [(from_manoury, to_manoury), ...]
        """
        valid_moves = []
        row_from, col_from = divmod(from_pos, self.size)

        is_queen = (player == "white" and not Bitboard.is_empty(self.white_queens, from_pos)) or \
                (player == "black" and not Bitboard.is_empty(self.black_queens, from_pos))
        
        # Definition of diagonal directions (forward and backward)
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)] if is_queen \
            else [(-1, -1), (-1, 1), (1, -1), (1, 1), (-2, -2), (-2, 2), (2, -2), (2, 2)]  

        for dx, dy in directions:
            if is_queen :
                row_to, col_to = row_from, col_from
                
                while True:
                    row_to += dx
                    col_to += dy

                    if not (0 <= row_to < self.size and 0 <= col_to < self.size):
                        break

                    to_pos = row_to * self.size + col_to

                    if self.is_valid_move(player, from_pos, to_pos, silent=True):
                        valid_moves.append((self.bit_position_to_manoury(from_pos), self.bit_position_to_manoury(to_pos)))
            else :
                row_to, col_to = row_from + dx, col_from + dy

                if 0 <= row_to < self.size and 0 <= col_to < self.size:
                    to_pos = row_to * self.size + col_to

                    if self.is_valid_move(player, from_pos, to_pos, silent=True) :
                        valid_moves.append((self.bit_position_to_manoury(from_pos), self.bit_position_to_manoury(to_pos)))

        return valid_moves

    # new factored version
    def all_valid_captures(self, player: str, from_pos: int, silent=False) -> list:
        """
        Returns all valid captures for a piece (pawn or queen) at a given position.

        :param player: "white" or "black"
        :param from_pos: Position of the bitboard piece.
        :return: List of valid captures [(from_manoury, to_manoury), ...]
        """
        valid_captures = []
        row_from, col_from = divmod(from_pos, self.size)

        ally_queens, enemy_pieces = (
            (self.white_queens, self.black_pawns | self.black_queens)
            if player == "white" else
            (self.black_queens, self.white_pawns | self.white_queens)
        )

        is_queen = not Bitboard.is_empty(ally_queens, from_pos) 

        # Directions of captures
        directions = [(-2, -2), (-2, 2), (2, -2), (2, 2)] if not is_queen \
            else [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for dx, dy in directions:
            found_enemy = False

            if is_queen :
                row_to, col_to = row_from, col_from 
                while True:
                    row_to += dx
                    col_to += dy

                    if not (0 <= row_to < self.size and 0 <= col_to < self.size):
                        break  # Exit the board

                    to_pos = row_to * self.size + col_to

                    if not Bitboard.is_empty(enemy_pieces, to_pos):
                        found_enemy = True

                    if found_enemy and self.is_valid_move(player, from_pos, to_pos, silent=True):
                        valid_captures.append((self.bit_position_to_manoury(from_pos), self.bit_position_to_manoury(to_pos)))            
            else :
                row_to, col_to = row_from + dx, col_from + dy

                if 0 <= row_to < self.size and 0 <= col_to < self.size:
                    to_pos = row_to * self.size + col_to

                    if self.is_valid_move(player, from_pos, to_pos, silent=True) :
                        valid_captures.append((self.bit_position_to_manoury(from_pos), self.bit_position_to_manoury(to_pos)))

        if not silent:
            print(f"Valid captures for {('queen' if Bitboard.is_empty(self.white_pawns | self.black_pawns, from_pos) else 'pawn')} at {self.bit_position_to_manoury(from_pos)}: {valid_captures}")
        
        return valid_captures
    
    def explore_capture_paths(self, player: str, from_pos: int) -> dict:
        """
        Explores all possible capture sequences for a given piece by actually simulating the captures.

        :param player: "white" or "black"
        :param from_pos: Starting position of the bitboard piece.
        :return: A dictionary where each initial capture is associated with the longest chain of captures.
        """
        capture_paths = {}

        # Recover all possible initial captures
        initial_captures = self.all_valid_captures(player, from_pos, silent=True)

        def simulate_captures(current_board, current_pos, path, captured_positions):
            """
            Recursive function that explores all possible capture sequences on a copy of the board.

            :param current_board: Copy of the game state where the capture is actually simulated.
            :param current_pos: Current position of the piece after a capture.
            :param path: List of positions crossed in this sequence.
            :param captured_positions: Set of positions already captured to avoid going over them again.
            :return: The longest path found.
            """
            next_captures = current_board.all_valid_captures(player, current_pos, silent=True)
            best_path = path  # Initializing with current path

            for capture in next_captures:
                next_pos = current_board.manoury_to_bit_position(int(capture[1]))  # Convert to bitboard

                # Find the position of the captured piece
                middle_pos = (current_pos + next_pos) // 2
                if middle_pos in captured_positions:
                    continue  # Avoid capturing the same piece twice

                # New copy of the board to simulate capture
                simulated_board = copy.deepcopy(current_board)
                simulated_board.execute_capture(player, current_pos, next_pos, silent=True)

                new_path = path + [capture[1]]
                new_captured_positions = captured_positions | {middle_pos}
                explored_path = simulate_captures(simulated_board, next_pos, new_path, new_captured_positions)

                # We only keep the longest sequence of captures
                if len(explored_path) > len(best_path):
                    best_path = explored_path

            return best_path

        # For each initial capture, explore possible sequences by simulating the capture
        for capture in initial_captures:
            to_pos = self.manoury_to_bit_position(int(capture[1]))  # Convert to bitboard
            
            # New copy of the board to simulate the initial capture
            simulated_board = copy.deepcopy(self)
            simulated_board.execute_capture(player, from_pos, to_pos, silent=True)

            best_chain = simulate_captures(simulated_board, to_pos, [capture[0], capture[1]], {from_pos})
            
            # We ensure that only the longest path is kept
            capture_paths[capture] = best_chain if len(best_chain) > 2 else [capture[0], capture[1]]

        return capture_paths

    def get_longest_capture_paths(self, player: str, from_pos: int, silent=False) -> list:
        """
        Finds and returns all longest capture chains for a given piece.

        :param player: "white" or "black"
        :param from_pos: Starting position of the bitboard piece.
        :return: List of lists representing the longest capture paths.
        """
        capture_paths = self.explore_capture_paths(player, from_pos)

        if not capture_paths:
            return []  # No chaining possible

        # Find the maximum length among the paths found
        max_length = max(len(path) for path in capture_paths.values())

        # Filter and keep only paths with this length
        longest_paths = [path for path in capture_paths.values() if len(path) == max_length]

        return longest_paths

    def execute_capture(self, player: str, from_pos: int, to_pos: int, silent=False):
        """
        Performs a capture and removes the captured opponent's piece.

        :param player: "white" or "black"
        :param from_pos: Initial position of the part.
        :param to_pos: Target position after capture.
        :param silent: If True, do not display any message.
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)

        if abs(row_to - row_from) == 2:  # Capture a pawn (only one intermediate square)
            middle_row = (row_from + row_to) // 2
            middle_col = (col_from + col_to) // 2
            middle_pos = middle_row * self.size + middle_col
        else:  # Capturing a Queen (Searching for the Intermediate Piece)
            step_row = 1 if row_to > row_from else -1
            step_col = 1 if col_to > col_from else -1
            current_row, current_col = row_from + step_row, col_from + step_col

            while current_row != row_to and current_col != col_to:
                middle_pos = current_row * self.size + current_col
                if not Bitboard.is_empty(self.black_pawns | self.black_queens | self.white_pawns | self.white_queens, middle_pos):
                    break
                current_row += step_row
                current_col += step_col

        # remove captured piece
        if player == "white":
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, middle_pos)
            self.black_queens = Bitboard.remove_piece(self.black_queens, middle_pos)
        else:
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, middle_pos)
            self.white_queens = Bitboard.remove_piece(self.white_queens, middle_pos)

        # Move the capturing piece
        if player == "white":
            if not Bitboard.is_empty(self.white_pawns, from_pos):
                self.white_pawns = Bitboard.move_piece(self.white_pawns, from_pos, to_pos)
                self.promote_pawn("white", to_pos, silent)
            else:
                self.white_queens = Bitboard.move_piece(self.white_queens, from_pos, to_pos)
        else:
            if not Bitboard.is_empty(self.black_pawns, from_pos):
                self.black_pawns = Bitboard.move_piece(self.black_pawns, from_pos, to_pos)
                self.promote_pawn("black", to_pos, silent)
            else:
                self.black_queens = Bitboard.move_piece(self.black_queens, from_pos, to_pos)

        # Display only if silent=False
        if not silent:
            print(f"Capture taken : {self.bit_position_to_manoury(from_pos)} -> {self.bit_position_to_manoury(to_pos)}, "
                f"captured piece in {self.bit_position_to_manoury(middle_pos)}")
            
    def execute_capture_sequence(self, player: str, from_pos: int, to_pos: int):
        """
        Performs all captures in a chain when the player enters only the last square.

        :param player: "white" or "black"
        :param from_pos: Starting position of the bitboard piece.
        :param to_pos: Final position chosen by the player in bitboard.
        """
        # Collect all possible capture chains
        all_capture_paths = self.get_longest_capture_paths(player, from_pos, silent=True)

        # Check if the destination matches the last box of a path
        for path in all_capture_paths:
            if self.manoury_to_bit_position(int(path[-1])) == to_pos:
                # Run all captures of the selected path
                print(f"\nPerforming Chained Capture : {path}\n")
                for i in range(len(path) - 1):
                    self.execute_capture(player, self.manoury_to_bit_position(int(path[i])),
                                        self.manoury_to_bit_position(int(path[i + 1])))
                print("\n")
                return  # Capture completed

        print("Error: The selected box does not correspond to a valid capture.")

    def display_all_valid_moves(self, player: str, silent=False) -> int:
        """
        Shows all possible moves (moves and captures) for a given player.
        Shows only pieces with at least one possible move.

        :param player: "white" or "black"
        :param silent: If True, does not display the moves but just returns the number of possible captures.
        :return: Number of possible captures.
        """
        if not silent:
            print(f"\n===== Possible moves for {player.upper()} =====")

        # Collect player's bitboards
        pieces = self.white_pawns | self.white_queens if player == "white" else self.black_pawns | self.black_queens

        capture_count = 0
        max_captures = []

        # First loop: Detect if there are any captures and display only those
        for pos in range(self.size * self.size):
            if not Bitboard.is_empty(pieces, pos):
                valid_captures = self.get_longest_capture_paths(player, pos, silent=True)
                if len(valid_captures) > len(max_captures):
                    max_captures = valid_captures
                if valid_captures and len(valid_captures) == len(max_captures):
                    if not silent:
                        print(f"\nPiece in {self.bit_position_to_manoury(pos)} :")
                        print(f"  Possible captures : {valid_captures}")
                    capture_count += 1
                    continue

        # Second loop: Display of available moves
        for pos in range(self.size * self.size):
            if not Bitboard.is_empty(pieces, pos):
                valid_moves = self.all_valid_moves(player, pos)                

                if not (len(max_captures) > 0) and valid_moves:
                    if not silent:
                        print(f"\nPiece in {self.bit_position_to_manoury(pos)} :")
                        print(f"  Possible moves : {valid_moves}")

        if not silent:
            print("========================================\n")
        return capture_count

    def promote_pawn(self, player: str, pos: int, silent=False):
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
            if not silent:
                print(f"White pawn at position {pos} is promoted to a queen!")
            return True
        elif player == "black" and row == 0:  # Black reaches first row
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, pos)
            self.black_queens = Bitboard.add_piece(self.black_queens, pos)
            if not silent:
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
        if self.all_valid_captures(player, from_pos, to_pos):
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

    def manoury_to_bit_position(self, manoury_number: int):
        """
        Converts a Manoury number (1 to (size*size)/2) to position in the bitboard (0 to size*size - 1).

        :param manoury_number: number between 1 to (size*size)/2
        :type manoury_number: int

        :return: Corresponding position in the bitboard.
        :rtype: int
        """
        if manoury_number < 1 or manoury_number > (self.size*self.size) / 2:
            print("The Manoury number must be between 1 and", (self.size*self.size) // 2)
            return
        
        # dynamic mapping calculation
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.size * self.size  # Total cells in bitboard
        
        for row in range(self.size):  # Route of lines
            for col in range(self.size):  # Column traversal
                bit_position = total_cells - 1 - (row * self.size + col)  # Position in the bitboard
                if (row + col) % 2 == 1:  # Black box only
                    if current_manoury <= 50:
                        manoury_to_bit[current_manoury] = bit_position
                        current_manoury += 1

        return manoury_to_bit[manoury_number]

    def bit_position_to_manoury(self, bit_position: int) -> int:
        """
        Converts a bitboard position (0 to size*size - 1) to a Manoury notation (1 to (size*size)/2).

        :param bit_position: Position in the bitboard.
        :type bit_position: int

        :return: Corresponding Manoury notation number.
        :rtype: int
        """
        total_cells = self.size * self.size  # Total cells in bitboard
        bit_to_manoury = {}
        current_manoury = 1

        for row in range(self.size):  # Iterate over rows
            for col in range(self.size):  # Iterate over columns
                current_bit_position = total_cells - 1 - (row * self.size + col)  # Compute bit position
                if (row + col) % 2 == 1:  # Only black squares
                    if current_manoury <= (total_cells // 2):
                        bit_to_manoury[current_bit_position] = current_manoury
                        current_manoury += 1

        return bit_to_manoury.get(bit_position, None)
    
    
    def generate_directions(self, is_queen: bool, color:str, capture: bool) -> dict:
        """
        Generates the possible directions for a piece (pawn or queen) according to the color and the type of move.

        :param is_queen: True if the piece is a queen, False if it is a pawn
        :type is_queen: bool
        :param color: "white" or "black"
        :type color: str
        :param capture: True if the move is a capture, False if it is a simple move
        :type capture: bool
        :return: Dictionary containing the possible directions for each diagonal
        :rtype: dict[str, list[int]]
        """
        if is_queen or capture:
            directions = {
                "NE": self.size - 1,
                "NW": self.size + 1,
                "SE": -self.size - 1,
                "SW": -self.size + 1
            }
        elif color == "white":
            directions = {
                "NE": self.size - 1,
                "NW": self.size + 1
            }
        else:
            directions = {
                "SE": -self.size - 1,
                "SW": -self.size + 1
            }

        if is_queen:
            return {dir_name: [shift * i for i in range(1, self.size)] for dir_name, shift in directions.items()}
        else:
            return {dir_name: [shift] for dir_name, shift in directions.items()}
        
    def legal_moves(self, player: str) -> list:
        """
        Generates all legal moves for a player.

        :param player: "white" ou "black"
        :type player: str
        :return: List of legal moves containing the starting and ending positions in Manoury notation
        :rtype: list
        """
        if player == "white":
            own_pawns = self.white_pawns
            own_queens = self.white_queens
            enemy_pieces = Bitboard.merge_bitboards(self.black_pawns, self.black_queens)
        else:
            own_pawns = self.black_pawns
            own_queens = self.black_queens
            enemy_pieces = Bitboard.merge_bitboards(self.white_pawns, self.white_queens)
        all_pieces = Bitboard.merge_bitboards(Bitboard.merge_bitboards(self.white_pawns, self.black_pawns),
                                            Bitboard.merge_bitboards(self.white_queens, self.black_queens))

        # Search for capture sequences
        capture_sequences = self.find_capture_sequences(player, False, own_pawns, own_queens, enemy_pieces, all_pieces) + self.find_capture_sequences(player, True, own_queens, own_pawns, enemy_pieces, all_pieces)
        if capture_sequences:
            return capture_sequences
        
        # If no capture is possible, search for simple moves
        simple_moves = self.find_simple_moves(player, False, own_pawns, all_pieces) + self.find_simple_moves(player, True, own_queens, all_pieces)
        if simple_moves:
            return simple_moves
        return []

    def find_simple_moves(self, player: str, is_queen: bool, own_pieces,all_pieces) -> list:
        """Find all possible simple moves for a player. (without capture)

        :param player: "white" or "black"
        :type player: str
        :param is_queen: True if we want to find moves for a queen, False if we want to find moves for a pawn
        :type is_queen: bool
        :param own_pieces: Current player's pieces bitboard (pawns or queens)
        :type own_pieces: int
        :param all_pieces: Bitboard containing all pieces on the board
        :type all_pieces: int
        :return: List of legal moves containing the starting and ending positions in Manoury notation
        :rtype: list
        """        
        legal_moves = []
        directions = self.generate_directions(is_queen, player, False)
        
        empty_neighbors = Bitboard.empty_neighbors_in_each_direction(own_pieces, directions, self.size, all_pieces)
        for direction, board in empty_neighbors.items():
            if board == 0:
                continue
            to_pos = Bitboard.get_list_position(board, self.size)
            for pos in to_pos:
                if is_queen:
                    index = 0
                    while True: # Find the starting position of the queen
                        from_pos = pos - directions[direction][index]
                        if Bitboard.is_empty(own_pieces, from_pos):
                            index += 1
                            if index < len(directions[direction]):
                                continue
                        else:
                            break
                else: # Find the starting position of the pawn
                    from_pos = pos - directions[direction][0]
                legal_moves.append([self.bit_position_to_manoury(from_pos), self.bit_position_to_manoury(pos)])
        return legal_moves

    def find_capture_sequences(self, player: str, is_queen: bool, own_pieces, ally_pieces, enemy_pieces, all_pieces) -> list:
        """
        Search for all possible capture sequences for a player.

        :param player: "white" or "black"
        :type player: str
        :param is_queen: True if the piece is a queen, False if it is a pawn
        :type is_queen: bool
        :param own_pieces: Current player's pieces bitboard (pawns or queens)
        :type own_pieces: int
        :param ally_pieces: The other player's pieces bitboard (pawns or queens)
        :type ally_pieces: int
        :param enemy_pieces: The opponent's pieces bitboard (pawns and queens)
        :type enemy_pieces: int
        :param all_pieces: Bitboard containing all pieces on the board
        :type all_pieces: int
        :return: List of capture sequences
        :rtype: list
        """
        directions = self.generate_directions(is_queen, player, True)
        if is_queen and own_pieces == 0:
            return []
        
        capture_sequences = []
        def explore_captures(current_pos, path, captured_positions):
            """
            Recursive function to explore all capture sequences.
            """
            enemy_neighbors = Bitboard.enemy_neighbors_in_each_direction(1 << current_pos, directions, enemy_pieces, ally_pieces)
            for direction, enemy_board in enemy_neighbors.items():
                if enemy_board == 0:
                    continue
                enemy_positions = Bitboard.get_list_position(enemy_board, self.size)
                for enemy_pos in enemy_positions:
                    new_directions = { direction: directions[direction] }
                    empty_neighbors = Bitboard.empty_neighbors_in_each_direction(1 << enemy_pos, new_directions, self.size, all_pieces)
                    empty_pos = Bitboard.get_list_position(empty_neighbors[direction], self.size) 
                    for to_pos in empty_pos:
                        if 0 <= to_pos < self.size * self.size and Bitboard.is_empty(all_pieces, to_pos) and enemy_pos not in captured_positions:
                            new_path = path + [self.bit_position_to_manoury(to_pos)]
                            new_captured_positions = captured_positions | {enemy_pos}
                            capture_sequences.append(new_path)
                            explore_captures(to_pos, new_path, new_captured_positions)

        initial_positions = Bitboard.get_list_position(own_pieces, self.size)
        for pos in initial_positions:
            explore_captures(pos, [self.bit_position_to_manoury(pos)], set())
        max_length = max(len(seq) for seq in capture_sequences) if capture_sequences else 0
        max_capture_sequences = [seq for seq in capture_sequences if len(seq) == max_length]
        return max_capture_sequences