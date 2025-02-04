class Board:
    def __init__(self):
        # Initialize the bitboards (64 bits)
        self.white_pawns = 0xAA55AA0000000000 # Initial position of white pawns 
        self.black_pawns = 0x00000000000000AA55AA  # Initial position of black pawns 
        self.white_queens = 0x0000000000000000  # No white queens at the beginning
        self.black_queens = 0x0000000000000000  # No black queens at the beginning

    def display_bitboard(self,bitboard):
        """Displays the 8x8 bitboard """
        for i in range(8):
            row=""
            for j in range(8):
                position = 1 << (i * 8 + j) # Compute the bit position
                row += "1 " if (bitboard & position) else "0 " # Show "1" if the bit is set
            print(row)
        print("\n")

    def display_board(self):
        """Displays the current state of the board"""
        print("White Pawns:")
        self.display_bitboard(self.white_pawns)
        
        print("Black Pawns:")
        self.display_bitboard(self.black_pawns)
        
        print("White Queens:")
        self.display_bitboard(self.white_queens)
        
        print("Black Queens:")
        self.display_bitboard(self.black_queens)

if __name__ == "__main__":
    board = Board()
    board.display_board()