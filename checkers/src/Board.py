class Board:
    def __init__(self, size: int = 8):
        """
        Initialise un damier vide avec la taille spécifiée.
        Par défaut, le plateau fait 8x8.
        """
        self.size = size
        self.grid = [["_" for _ in range(size)] for _ in range(size)]  # Remplissage temporaire
        self.initialize_pieces()

    
    def display_board(self):
        """
        Affiche le damier en mode ASCII.
        """
        print("\n  " + " ".join(str(i) for i in range(self.size)))  # Affichage des numéros de colonne
        for row_idx, row in enumerate(self.grid):
            print(f"{row_idx} " + " ".join(row))  # Affichage des numéros de ligne et du contenu
        print()



    def initialize_pieces(self):
        """
        Initialise temporairement les pions sur le plateau (sans bitboard).
        """

        if self.size == 8 :
            n = 3
        elif self.size == 10:
            n = 4
        else : n = 5

        for row in range(n):  # Trois premières lignes pour les noirs
            for col in range(self.size):
                if (row + col) % 2 == 0:  # Cases noires uniquement
                    self.grid[row][col] = "x"
        
        for row in range(self.size - n, self.size):  # Trois dernières lignes pour les blancs
            for col in range(self.size):
                if (row + col) % 2 == 1:
                    self.grid[row][col] = "o"


if __name__ == "__main__":
    board = Board(10)
    board.display_board()