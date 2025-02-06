class Board:
    def __init__(self, size=8):
        self.size = size
        self.white_pawns, self.black_pawns, self.white_queens, self.black_queens = self.initialize_board()

    def initialize_board(self):
        white_pawns = 0
        black_pawns = 0
        white_queens = 0
        black_queens = 0

        if self.size == 8:
            white_pawns = 0xAA55AA0000000000
            black_pawns = 0x00000000000000AA55AA
        elif self.size == 10:
            for row in range(4):  # 4 rows of pawns
                for col in range(self.size):
                    if (row + col) % 2 == 1:
                        pos = row * self.size + col
                        white_pawns |= (1 << pos)
                    
                    pos_black = (self.size * self.size - 1) - (row * self.size + col)
                    if (row + col) % 2 == 1:
                        black_pawns |= (1 << pos_black)
        elif self.size == 12:
            for row in range(5):  # 5 rows of pawns
                for col in range(self.size):
                    if (row + col) % 2 == 1:
                        pos = row * self.size + col
                        white_pawns |= (1 << pos)
                    
                    pos_black = (self.size * self.size - 1) - (row * self.size + col)
                    if (row + col) % 2 == 1:
                        black_pawns |= (1 << pos_black)
        
        return white_pawns, black_pawns, white_queens, black_queens

    def bitboard_to_grid(bitboard: int, symbol: str, size: int) -> list:
        """
        Convertit un bitboard en une grille size x size avec le symbole donné pour les pièces.
        """
        binary = format(bitboard, f'0{size*size}b')  # Convertit en binaire (size*size bits)
        grid = [[symbol if binary[i * size + j] == '1' else "_" for j in range(size)] for i in range(size)]
        return grid
    
    def generate_board_display(self):
        """
        Génère une grille ASCII en fusionnant tous les bitboards.
        """
        board = [["_" for _ in range(self.size)] for _ in range(self.size)]

        # Générer les grilles à partir des bitboards
        white_pawns_grid = self.bitboard_to_grid(self.white_pawns, "o", self.size)
        black_pawns_grid = self.bitboard_to_grid(self.black_pawns, "x", self.size)
        white_queens_grid = self.bitboard_to_grid(self.white_queens, "O", self.size)
        black_queens_grid = self.bitboard_to_grid(self.black_queens, "X", self.size)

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
        Affiche le plateau avec les coordonnées.
        """
        board = self.generate_board_display()
        print("\n  " + " ".join(str(i) for i in range(self.size)))  # Numéros de colonnes
        for idx, row in enumerate(board):
            print(f"{idx} " + " ".join(row))  # Affichage avec numéros de ligne
        print()

    

