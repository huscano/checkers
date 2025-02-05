class Board:
    def __init__(self, size: int = 8):
        """
        Initialise le damier avec des bitboards pour représenter les pièces.
        """
        self.size = size
        
    
    @staticmethod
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

# Test d'affichage du damier
if __name__ == "__main__":
    board_instance = Board(size=10)  # Exemple avec un damier 10x10
    board_instance.display_board()
