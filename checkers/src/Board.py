"""Board module."""
from .Config import Config
from .bitboard import Bitboard


class Board:
    """Class representing the game board."""

    def __init__(self, size=8):
        self.size = size
        (
            self.white_pawns,
            self.black_pawns,
            self.white_queens,
            self.black_queens,
        ) = self.initialize_board()

    def initialize_board(self):
        """
        Initialize the bitboards whith 0 on empty case and 1 on the case occupied by a piece.

        :return: 4 bitboards(white pawn/queen and black pawn/quenn)
                 representing the initial state of the game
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
        binary = format(
            bitboard, f"0{self.size*self.size}b"
        )  # Converts to binary (size*size bits)
        grid = [
            [
                symbol if binary[i * self.size + j] == "1" else "_"
                for j in range(self.size)
            ]
            for i in range(self.size)
        ]
        return grid

    def generate_board_display(self):
        """
        Generates an ASCII grid by merging all bitboards.
        White pawn are reprensting by 'o', whith queen by 'O', black pawn by'x', black queen by 'X'.

        :return: a board representing the game with '_' on empty case, 'x'
                 and 'o' for black and white pawn and 'X' and 'O' for black and white queen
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

    def promote_pawn(self, player: str, pos: int, silent=True):
        """
        Promotes a pawn to a queen if it reaches the last row.

        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param pos: position where the piece need to go.
                    The given position need to be the bit number not the manoury notation.
        :type pos: int

        :return: True if the pawn is promote, False otherwise
        :rtype: bool
        """
        row = pos // self.size  # Get row index

        if player == "white" and row == self.size - 1:  # White reaches last row
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, pos)
            self.white_queens = Bitboard.add_piece(self.white_queens, pos)
            if not silent:
                print(
                    Config._("White pawn at position %s is promoted to a queen !")
                    % str(pos)
                )
            return True
        if player == "black" and row == 0:  # Black reaches first row
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, pos)
            self.black_queens = Bitboard.add_piece(self.black_queens, pos)
            if not silent:
                print(
                    Config._("White pawn at position %s is promoted to a queen !")
                    % str(pos)
                )
            return True

        return False

    def multiple_move(self, player: str, moves: list, capture: list):
        """
        Makes a sequence of moves for a player.

        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param moves: List of tuples containing the starting and ending positions of each move
        :type moves: list
        """
        for i in range(len(moves) - 1):
            self.make_move(player, moves[i], moves[i + 1], capture[i])
        self.promote_pawn(player, moves[-1])

    def make_move(self, player: str, from_pos: int, to_pos: int, capture_piece: int):
        """
        Moves a piece from one position to another if the move is legal.

        :param player: The player (J1 or J2) which make the move
        :type player: str

        :param from_pos: position where the piece come from.
                         The given position need to be the bit number not the manoury notation.
        :type from_pos: int

        :param to_pos: position where the piece need to go.
                       The given position need to be the bit number not the manoury notation.
        :type to_pos: int
        """

        if player == "white":
            if not Bitboard.is_empty(self.white_pawns, from_pos):
                self.white_pawns = Bitboard.move_piece(
                    self.white_pawns, from_pos, to_pos
                )
            else:
                self.white_queens = Bitboard.move_piece(
                    self.white_queens, from_pos, to_pos
                )
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, capture_piece)
            self.black_queens = Bitboard.remove_piece(self.black_queens, capture_piece)
        else:
            if not Bitboard.is_empty(self.black_pawns, from_pos):
                self.black_pawns = Bitboard.move_piece(
                    self.black_pawns, from_pos, to_pos
                )
            else:
                self.black_queens = Bitboard.move_piece(
                    self.black_queens, from_pos, to_pos
                )
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, capture_piece)
            self.white_queens = Bitboard.remove_piece(self.white_queens, capture_piece)

    def manoury_to_bit_position(self, manoury_number: int):
        """
        Converts a Manoury number (1 to (size*size)/2)
        to position in the bitboard (0 to size*size - 1).

        :param manoury_number: number between 1 to (size*size)/2
        :type manoury_number: int

        :return: Corresponding position in the bitboard.
        :rtype: int
        """
        if manoury_number < 1 or manoury_number > (self.size * self.size) / 2:
            print(
                Config._("The Manoury number must be between 1 and %s")
                % str((self.size * self.size) // 2)
            )
            return None

        # dynamic mapping calculation
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.size * self.size  # Total cells in bitboard

        for row in range(self.size):  # Route of lines
            for col in range(self.size):  # Column traversal
                bit_position = (
                    total_cells - 1 - (row * self.size + col)
                )  # Position in the bitboard
                if (row + col) % 2 == 1:  # Black box only
                    if current_manoury <= 50:
                        manoury_to_bit[current_manoury] = bit_position
                        current_manoury += 1

        return manoury_to_bit[manoury_number]

    def bit_position_to_manoury(self, bit_position: int) -> int:
        """
        Converts a bitboard position (0 to size*size - 1)
        to a Manoury notation (1 to (size*size)/2).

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
                current_bit_position = (
                    total_cells - 1 - (row * self.size + col)
                )  # Compute bit position
                if (row + col) % 2 == 1:  # Only black squares
                    if current_manoury <= (total_cells // 2):
                        bit_to_manoury[current_bit_position] = current_manoury
                        current_manoury += 1

        return bit_to_manoury.get(bit_position, None)

    def generate_directions(self, is_queen: bool, color: str, capture: bool) -> dict:
        """
        Generates the possible directions for a piece (pawn or queen)
        according to the color and the type of move.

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
                "SW": -self.size + 1,
            }
        elif color == "white":
            directions = {"NE": self.size - 1, "NW": self.size + 1}
        else:
            directions = {"SE": -self.size - 1, "SW": -self.size + 1}

        if is_queen:
            return {
                dir_name: [shift * i for i in range(1, self.size)]
                for dir_name, shift in directions.items()
            }
        return {dir_name: [shift] for dir_name, shift in directions.items()}

    def legal_moves(self, player: str) -> list:
        """
        Generates all legal moves for a player.

        :param player: "white" ou "black"
        :type player: str
        :return: List of tuples (legal move, captured pieces (0 if no capture))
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
        all_pieces = Bitboard.merge_bitboards(
            Bitboard.merge_bitboards(self.white_pawns, self.black_pawns),
            Bitboard.merge_bitboards(self.white_queens, self.black_queens),
        )

        # Search for capture sequences
        capture_sequences = self.find_capture_sequences(
            player, False, own_pawns, own_queens, enemy_pieces, all_pieces
        ) + self.find_capture_sequences(
            player, True, own_queens, own_pawns, enemy_pieces, all_pieces
        )
        if capture_sequences:
            return capture_sequences

        # If no capture is possible, search for simple moves
        simple_moves = self.find_simple_moves(
            player, False, own_pawns, all_pieces
        ) + self.find_simple_moves(player, True, own_queens, all_pieces)
        return simple_moves if simple_moves else []

    def find_simple_moves(
        self, player: str, is_queen: bool, own_pieces, all_pieces
    ) -> list:
        """Find all possible simple moves for a player. (without capture)

        :param player: "white" or "black"
        :type player: str
        :param is_queen: True if we want to find moves for a queen,
                         False if we want to find moves for a pawn
        :type is_queen: bool
        :param own_pieces: Current player's pieces bitboard (pawns or queens)
        :type own_pieces: int
        :param all_pieces: Bitboard containing all pieces on the board
        :type all_pieces: int
        :return: List of legal moves containing the starting and ending positions
        :rtype: list
        """
        legal_moves = []
        directions = self.generate_directions(is_queen, player, False)

        empty_neighbors = Bitboard.empty_neighbors_in_each_direction(
            own_pieces, directions, self.size, all_pieces
        )
        for direction, board in empty_neighbors.items():
            if board == 0:
                continue
            to_pos = Bitboard.get_list_position(board, self.size)
            for pos in to_pos:
                if is_queen:
                    from_pos = pos
                    while True:
                        from_pos -= directions[direction][0]
                        if Bitboard.is_empty(
                            own_pieces, from_pos
                        ) and Bitboard.is_empty(all_pieces, from_pos):
                            continue
                        if not Bitboard.is_empty(own_pieces, from_pos):
                            legal_moves.append(([from_pos, pos], [0]))
                        break
                else:  # Find the starting position of the pawn
                    from_pos = pos - directions[direction][0]
                    legal_moves.append(([from_pos, pos], [0]))
        return legal_moves

    def find_capture_sequences(
        self,
        player: str,
        is_queen: bool,
        own_pieces,
        ally_pieces,
        enemy_pieces,
        all_pieces,
    ) -> list:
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
        :return: List of tuples (capture sequence, captured pieces)
        :rtype: list
        """
        directions = self.generate_directions(is_queen, player, True)
        if is_queen and own_pieces == 0:
            return []

        capture_sequences = []

        def explore_captures(current_pos, path, captured_positions, pieces):
            """
            Recursive function to explore all capture sequences.
            """
            new_ally_pieces = Bitboard.remove_piece(ally_pieces, path[0])
            new_all_pieces = Bitboard.remove_piece(all_pieces, path[0])
            enemy_neighbors = Bitboard.enemy_neighbors_in_each_direction(
                1 << current_pos, directions, enemy_pieces, new_ally_pieces
            )
            for direction, enemy_board in enemy_neighbors.items():
                if enemy_board == 0:
                    continue
                enemy_positions = Bitboard.get_list_position(enemy_board, self.size)
                for enemy_pos in enemy_positions:
                    new_directions = {direction: directions[direction]}
                    if enemy_pos + directions[direction][0] < 0:
                        continue
                    if not Bitboard.is_empty(
                        new_all_pieces, enemy_pos + directions[direction][0]
                    ):  # verify there's no piece behind the enemy
                        continue
                    free_path = True
                    copy_enemy_pos = enemy_pos
                    while (
                        copy_enemy_pos - directions[direction][0] != current_pos
                    ):  # verify there's no other piece between the enemy and the current piece
                        if not Bitboard.is_empty(
                            all_pieces, copy_enemy_pos - directions[direction][0]
                        ):
                            free_path = False
                            break
                        copy_enemy_pos -= directions[direction][0]
                    if not free_path:
                        continue
                    empty_neighbors = Bitboard.empty_neighbors_in_each_direction(
                        1 << enemy_pos, new_directions, self.size, new_all_pieces
                    )
                    empty_pos = Bitboard.get_list_position(
                        empty_neighbors[direction], self.size
                    )
                    for to_pos in empty_pos:
                        if not self.path_clear_between_positions(
                            enemy_pos, to_pos, new_all_pieces, directions[direction][0]
                        ):
                            continue
                        if (
                            0 <= to_pos < self.size * self.size
                            and Bitboard.is_empty(new_all_pieces, to_pos)
                            and enemy_pos not in captured_positions
                        ):
                            new_path = path + [to_pos]
                            new_captured_positions = captured_positions + [enemy_pos]
                            capture_sequences.append((new_path, new_captured_positions))
                            explore_captures(
                                to_pos, new_path, new_captured_positions, pieces
                            )

        initial_positions = Bitboard.get_list_position(own_pieces, self.size)
        for pos in initial_positions:
            explore_captures(pos, [pos], [], own_pieces)
        max_length = (
            max(len(seq[0]) for seq in capture_sequences) if capture_sequences else 0
        )
        max_capture_sequences = [
            seq for seq in capture_sequences if len(seq[0]) == max_length
        ]
        return max_capture_sequences

    def path_clear_between_positions(
        self, from_pos: int, to_pos: int, all_pieces: int, direction: int
    ) -> bool:
        """
        Verifies if the path between two positions is clear of pieces.

        :param from_pos: Starting position
        :type from_pos: int
        :param to_pos: Ending position
        :type to_pos: int
        :param all_pieces: Bitboard containing all pieces on the board
        :type all_pieces: int
        :return: True if the path is clear, False otherwise
        :rtype: bool
        """
        # Verify there's no allied piece between the captured piece and the final position
        path_clear = True
        step = direction
        intermediate_pos = from_pos + step
        while intermediate_pos != to_pos:
            if not Bitboard.is_empty(all_pieces, intermediate_pos):
                path_clear = False
                break
            intermediate_pos += step
        if not path_clear:
            return False
        return True

    def reset_board(self):
        """
        Resets the board to its initial state.
        """
        (
            self.white_pawns,
            self.black_pawns,
            self.white_queens,
            self.black_queens,
        ) = self.initialize_board()

    def bit_count(self, bitboard: int) -> int:
        """
        Counts the number of set bits in the bitboard."

        :return: Number of set bits
        :rtype: int
        """
        return bin(bitboard).count("1")

    def control_score(self, color):
        """
        Calcule le score de contrôle du plateau pour une couleur donnée.
        Le score est la somme des valeurs des cases occupées par les pièces de cette couleur.
        La taille du plateau est prise en compte dynamiquement.

        :param color: Couleur des pièces (white ou black)
        :type color: str
        :return: Score de contrôle du plateau
        :rtype
        """
        board_values = [
            [min(i + 1, self.size - i, j + 1, self.size - j) for j in range(self.size)]
            for i in range(self.size)
        ]

        score = 0
        for row in range(self.size):
            for col in range(self.size):
                piece = self.get_piece_at(row, col)
                if piece and piece["color"] == color:
                    score += board_values[row][col]
        return score

    def get_piece_at(self, row, col):
        """
        Retourne la pièce située à la position (row, col) ou None si la case est vide.

        :param row: Ligne de la case
        :type row: int
        :param col: Colonne de la case
        :type col: int
        :return: Dictionnaire représentant la pièce (couleur et type) ou None
        :rtype: dict | None
        """
        position = self.size * row + col

        if self.white_pawns & (1 << position):
            return {"color": "white", "type": "pawn"}
        if self.white_queens & (1 << position):
            return {"color": "white", "type": "queen"}
        if self.black_pawns & (1 << position):
            return {"color": "black", "type": "pawn"}
        if self.black_queens & (1 << position):
            return {"color": "black", "type": "queen"}

        return None

    def count_isolated_pawns(self, color):
        """
        Compte le nombre de pions isolés (pas d'alliés adjacents horizontalement).

        :param color: Couleur des pions à analyser ("white" ou "black").
        :type color: str
        :return: Nombre de pions isolés
        :rtype: int
        """
        pawns = self.white_pawns if color == "white" else self.black_pawns
        isolated_count = 0

        for row in range(self.size):
            for col in range(self.size):
                pos = self.size * row + col
                if pawns & (1 << pos):  # Il y a un pion ici
                    left = (col > 0) and (pawns & (1 << (pos - 1)))
                    right = (col < self.size - 1) and (pawns & (1 << (pos + 1)))
                    if not left and not right:
                        isolated_count += 1

        return isolated_count

    def pawns_near_promotion(self, color):
        """
        Compte le nombre de pions proches de la promotion (dernière rangée).

        :param color: Couleur des pions à analyser ("white" ou "black").
        :type color: str
        :return: Nombre de pions proches de la promotion
        :rtype: int
        """
        pawns = self.white_pawns if color == "white" else self.black_pawns
        last_two_rows = (
            range(self.size - 2, self.size) if color == "white" else range(0, 2)
        )
        promotion_count = 0

        for row in last_two_rows:
            for col in range(self.size):
                pos = self.size * row + col
                if pawns & (1 << pos):
                    promotion_count += 1

        return promotion_count
