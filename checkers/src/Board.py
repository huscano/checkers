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