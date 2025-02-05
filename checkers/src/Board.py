class Board:
    def __init__(self, size=8):
        self.size = size
        self.white_pawns, self.black_pawns = self.initialize_pawns()
        self.white_queens = 0 
        self.black_queens = 0

    def initialize_pawns(self):
        white_pawns = 0
        black_pawns = 0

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
        
        return white_pawns, black_pawns

    def display_bitboard(self, bitboard):
        for i in range(self.size):
            row = ""
            for j in range(self.size):
                position = 1 << (i * self.size + j)
                row += "1 " if (bitboard & position) else "0 "
            print(row)
        print("\n")

    def display_board(self):
        """Displays the current state of the board."""
        print("White Pawns:")
        self.display_bitboard(self.white_pawns)
        
        print("Black Pawns:")
        self.display_bitboard(self.black_pawns)
        
        print("White Queens:")
        self.display_bitboard(self.white_queens)
        
        print("Black Queens:")
        self.display_bitboard(self.black_queens)

if __name__ == "__main__":
    size = int(input("Enter board size (8, 10, or 12): "))
    board = Board(size)
    board.display_board()