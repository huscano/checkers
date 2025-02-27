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

    # nouvelle version factorisé qui marche
    def is_valid_move(self, player: str, from_pos: int, to_pos: int, silent=False) -> bool:
        """
        Vérifie si un mouvement est valide selon les règles des dames.

        :param player: "white" ou "black"
        :param from_pos: Position de départ
        :param to_pos: Position d'arrivée
        :param silent: Si True, ne pas afficher les messages d'erreur
        :return: True si le mouvement est valide, False sinon
        """
        # faire la différence entre ami et enemi 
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

        # Vérifier que to_pos est dans les limites
        if to_pos < 0 or to_pos >= self.size * self.size:
            print("Error: The target position is out of bounds.")
            return False

        # Vérifier que la position cible est vide
        occupied_positions = self.white_pawns | self.black_pawns | self.white_queens | self.black_queens
        if not Bitboard.is_empty(occupied_positions, to_pos):
            if not silent:
                print("Error: The target position is occupied.")
            return False

        # Vérifier s'il s'agit d'un pion ou d'une dame
        is_queen = not Bitboard.is_empty(ally_queens, from_pos)

        
        # Vérifier le déplacement en diagonale
        if col_diff != abs(row_diff):
            print(f"Error: {'Queens' if is_queen else 'Pawns'} must move diagonally.")
            return False

        # Cas des pions
        if not is_queen:
            if abs(row_diff) == 1:
                # Vérifier si le pion ne recule pas sauf en capture
                if (player == "white" and row_diff < 0) or (player == "black" and row_diff > 0):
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

        # Cas des dames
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
    
    # nouvelle version factorisé qui marche
    def all_valid_moves(self, player: str, from_pos: int) -> list:
        """
        Retourne tous les mouvements valides (simples et captures) pour un pion donné en notation Manoury.

        :param player: "white" ou "black"
        :param from_pos: Position du pion en bitboard
        :return: Liste des positions valides [(from_manoury, to_manoury), ...]
        """
        valid_moves = []
        row_from, col_from = divmod(from_pos, self.size)

        is_queen = (player == "white" and not Bitboard.is_empty(self.white_queens, from_pos)) or \
                (player == "black" and not Bitboard.is_empty(self.black_queens, from_pos))
        
        # Définition des directions diagonales (avant et arrière)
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

    # nouvelle version factorisé
    def all_valid_captures(self, player: str, from_pos: int, silent=False) -> list:
        """
        Retourne toutes les captures valides pour une pièce (pion ou dame) à une position donnée.

        :param player: "white" ou "black"
        :param from_pos: Position de la pièce en bitboard.
        :return: Liste des captures valides [(from_manoury, to_manoury), ...]
        """
        valid_captures = []
        row_from, col_from = divmod(from_pos, self.size)

        ally_queens, enemy_pieces = (
            (self.white_queens, self.black_pawns | self.black_queens)
            if player == "white" else
            (self.black_queens, self.white_pawns | self.white_queens)
        )

        is_queen = not Bitboard.is_empty(ally_queens, from_pos) 

        # Directions des captures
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
                        break  # Sort du plateau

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
        Explore toutes les séquences de captures possibles pour une pièce donnée en simulant réellement les prises.

        :param player: "white" ou "black"
        :param from_pos: Position de départ de la pièce en bitboard.
        :return: Un dictionnaire où chaque capture initiale est associée à l'enchaînement de captures le plus long.
        """
        capture_paths = {}

        # Récupérer toutes les captures initiales possibles
        initial_captures = self.all_valid_captures(player, from_pos, silent=True)

        # print(f"\n initial_captures dans expl_capt = {initial_captures}")

        def simulate_captures(current_board, current_pos, path, captured_positions):
            """
            Fonction récursive qui explore toutes les séquences de captures possibles sur une copie du plateau.

            :param current_board: Copie de l'état du jeu où la capture est réellement simulée.
            :param current_pos: Position actuelle de la pièce après une capture.
            :param path: Liste des positions traversées dans cette séquence.
            :param captured_positions: Ensemble des positions déjà capturées pour éviter de repasser dessus.
            :return: Le chemin le plus long trouvé.
            """
            next_captures = current_board.all_valid_captures(player, current_pos, silent=True)
            best_path = path  # Initialisation avec le chemin actuel

            for capture in next_captures:
                next_pos = current_board.manoury_to_bit_position(int(capture[1]))  # Convertir en bitboard

                # Trouver la position de la pièce capturée
                middle_pos = (current_pos + next_pos) // 2
                if middle_pos in captured_positions:
                    continue  # Évite de capturer deux fois la même pièce

                # Nouvelle copie du plateau pour simuler la capture
                simulated_board = copy.deepcopy(current_board)
                simulated_board.execute_capture(player, current_pos, next_pos, silent=True)

                new_path = path + [capture[1]]
                new_captured_positions = captured_positions | {middle_pos}
                explored_path = simulate_captures(simulated_board, next_pos, new_path, new_captured_positions)

                # On garde uniquement l'enchaînement de captures le plus long
                if len(explored_path) > len(best_path):
                    best_path = explored_path

            return best_path

        # Pour chaque capture initiale, explorer les enchaînements possibles en simulant la capture
        for capture in initial_captures:
            to_pos = self.manoury_to_bit_position(int(capture[1]))  # Convertir en bitboard
            
            # Nouvelle copie du plateau pour simuler la capture initiale
            simulated_board = copy.deepcopy(self)
            simulated_board.execute_capture(player, from_pos, to_pos, silent=True)

            best_chain = simulate_captures(simulated_board, to_pos, [capture[0], capture[1]], {from_pos})
            
            # On s'assure que seul le chemin le plus long est conservé
            capture_paths[capture] = best_chain if len(best_chain) > 2 else [capture[0], capture[1]]

        return capture_paths

    def get_longest_capture_paths(self, player: str, from_pos: int, silent=False) -> list:
        """
        Trouve et retourne tous les enchaînements de captures les plus longs pour une pièce donnée.

        :param player: "white" ou "black"
        :param from_pos: Position de départ de la pièce en bitboard.
        :return: Liste de listes représentant les chemins de captures les plus longs.
        """
        capture_paths = self.explore_capture_paths(player, from_pos)

        if not capture_paths:
            return []  # Aucun enchaînement possible

        # Trouver la longueur maximale parmi les chemins trouvés
        max_length = max(len(path) for path in capture_paths.values())

        # Filtrer et garder uniquement les chemins ayant cette longueur
        longest_paths = [path for path in capture_paths.values() if len(path) == max_length]

        return longest_paths

    def execute_capture(self, player: str, from_pos: int, to_pos: int, silent=False):
        """
        Effectue une capture et supprime la pièce adverse capturée.

        :param player: "white" or "black"
        :param from_pos: Position initiale de la pièce.
        :param to_pos: Position cible après la capture.
        :param silent: Si True, n'affiche aucun message.
        """
        row_from, col_from = divmod(from_pos, self.size)
        row_to, col_to = divmod(to_pos, self.size)

        if abs(row_to - row_from) == 2:  # Capture d'un pion (une seule case intermédiaire)
            middle_row = (row_from + row_to) // 2
            middle_col = (col_from + col_to) // 2
            middle_pos = middle_row * self.size + middle_col
        else:  # Capture d'une dame (recherche de la pièce intermédiaire)
            step_row = 1 if row_to > row_from else -1
            step_col = 1 if col_to > col_from else -1
            current_row, current_col = row_from + step_row, col_from + step_col

            while current_row != row_to and current_col != col_to:
                middle_pos = current_row * self.size + current_col
                if not Bitboard.is_empty(self.black_pawns | self.black_queens | self.white_pawns | self.white_queens, middle_pos):
                    break
                current_row += step_row
                current_col += step_col

        # Supprimer la pièce capturée
        if player == "white":
            self.black_pawns = Bitboard.remove_piece(self.black_pawns, middle_pos)
            self.black_queens = Bitboard.remove_piece(self.black_queens, middle_pos)
        else:
            self.white_pawns = Bitboard.remove_piece(self.white_pawns, middle_pos)
            self.white_queens = Bitboard.remove_piece(self.white_queens, middle_pos)

        # Déplacer la pièce capturante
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

        # Affichage uniquement si silent=False
        if not silent:
            print(f"Capture effectuée : {self.bit_position_to_manoury(from_pos)} -> {self.bit_position_to_manoury(to_pos)}, "
                f"pièce capturée en {self.bit_position_to_manoury(middle_pos)}")
            
    def execute_capture_sequence(self, player: str, from_pos: int, to_pos: int):
        """
        Exécute toutes les captures d'un enchaînement lorsque le joueur entre uniquement la dernière case.

        :param player: "white" ou "black"
        :param from_pos: Position de départ de la pièce en bitboard.
        :param to_pos: Position finale choisie par le joueur en bitboard.
        """
        # Récupérer tous les enchaînements de captures possibles
        all_capture_paths = self.get_longest_capture_paths(player, from_pos, silent=True)

        # Vérifier si la destination correspond à la dernière case d'un chemin
        for path in all_capture_paths:
            if self.manoury_to_bit_position(int(path[-1])) == to_pos:
                # Exécuter toutes les captures du chemin sélectionné
                print(f"\n\nExécution de la capture enchaînée : {path}\n\n")
                for i in range(len(path) - 1):
                    self.execute_capture(player, self.manoury_to_bit_position(int(path[i])),
                                        self.manoury_to_bit_position(int(path[i + 1])))
                return  # Capture terminée

        print("Erreur : La case choisie ne correspond pas à une capture valide.")

    # 1er
    # def display_all_valid_moves(self, player: str, silent=False) -> int:
    #     """
    #     Affiche tous les coups possibles (déplacements et captures) pour un joueur donné.
    #     N'affiche que les pièces ayant au moins un mouvement possible.

    #     :param player: "white" ou "black"
    #     """
    #     if not silent :
    #         print(f"\n===== Coups possibles pour {player.upper()} =====")
        
    #     # Récupérer les bitboards du joueur
    #     if player == "white":
    #         pieces = self.white_pawns | self.white_queens
    #     else:
    #         pieces = self.black_pawns | self.black_queens

    #     capture_count = 0
    #     max_captures = []

    #     # Parcourir chaque case du plateau
    #     for pos in range(self.size * self.size):
    #         if not Bitboard.is_empty(pieces, pos):  # Si une pièce du joueur est présente
    #             valid_moves = self.all_valid_moves(player, pos)
    #             valid_captures = self.get_longest_capture_paths(player, pos, silent=True)
    #             if len(valid_captures) > len(max_captures):
    #                 max_captures = valid_captures

    #             if valid_captures != []:
    #                 if valid_captures != [] and len(max_captures) == len(valid_captures):
    #                     if not silent :
    #                         print(f"\nPièce en {self.bit_position_to_manoury(pos)} :")
    #                         print(f"  Captures possibles : {valid_captures}")
    #                     capture_count += 1
    #                     continue
    #             else :
    #                 if capture_count == 0 and valid_moves != []:
    #                     if not silent :
    #                         print(f"\nPièce en {self.bit_position_to_manoury(pos)} :")
    #                         print(f"  Déplacements possibles : {valid_moves}")

    #     if not silent :
    #         print("========================================\n")
    #     return capture_count

    # deuxieme
    def display_all_valid_moves(self, player: str, silent=False) -> int:
        """
        Affiche tous les coups possibles (déplacements et captures) pour un joueur donné.
        N'affiche que les pièces ayant au moins un mouvement possible.

        :param player: "white" ou "black"
        :param silent: Si True, n'affiche pas les coups mais retourne juste le nombre de captures possibles.
        :return: Nombre de captures possibles.
        """
        if not silent:
            print(f"\n===== Coups possibles pour {player.upper()} =====")

        # Récupérer les bitboards du joueur
        pieces = self.white_pawns | self.white_queens if player == "white" else self.black_pawns | self.black_queens

        capture_count = 0
        max_captures = []

        # Première boucle : Détecter s'il y a des captures et n'afficher que celles-ci
        for pos in range(self.size * self.size):
            if not Bitboard.is_empty(pieces, pos):
                valid_captures = self.get_longest_capture_paths(player, pos, silent=True)
                if len(valid_captures) > len(max_captures):
                    max_captures = valid_captures
                if valid_captures and len(valid_captures) == len(max_captures):
                    if not silent:
                        print(f"\nPièce en {self.bit_position_to_manoury(pos)} :")
                        print(f"  Captures possibles : {valid_captures}")
                    capture_count += 1
                    continue

        # Si une capture est détectée, ne pas afficher les déplacements simples
        has_captures = len(max_captures) > 0

        # Seconde boucle : Affichage des déplacements disponibles
        for pos in range(self.size * self.size):
            if not Bitboard.is_empty(pieces, pos):
                valid_moves = self.all_valid_moves(player, pos)                

                if not has_captures and valid_moves:
                    if not silent:
                        print(f"\nPièce en {self.bit_position_to_manoury(pos)} :")
                        print(f"  Déplacements possibles : {valid_moves}")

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
    
    