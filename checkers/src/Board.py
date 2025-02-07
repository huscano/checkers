from bitboard import move_piece

class Board:
    def __init__(self, size=8):
        self.size = size
        self.white_pawns, self.black_pawns, self.white_queens, self.black_queens = self.initialize_board()

    def initialize_board(self):
        """
        Intitialize the bitboards
        """
        white_queens = 0
        black_queens = 0

        if self.size == 8:
            white_pawns = 0x00000000000000AA55AA
            black_pawns = 0xAA55AA0000000000
        elif self.size == 10:
            white_pawns = 0x556AA556AA
            black_pawns = 0xAA955AA955000000000000000  
        elif self.size == 12:
            white_pawns = 0xAAA555AAA555AAA
            black_pawns = 0x1554AAB554AAB554000000000000000000000
        
        return white_pawns, black_pawns, white_queens, black_queens

    def bitboard_to_grid(self, bitboard: int, symbol: str) -> list:
        """
        Converts a bitboard into a size x size grid with the given symbol for the pieces.
        """
        binary = format(bitboard, f'0{self.size*self.size}b')  # Converts to binary (size*size bits)
        grid = [[symbol if binary[i * self.size + j] == '1' else "_" for j in range(self.size)] for i in range(self.size)]
        return grid
    
    def generate_board_display(self):
        """
        Generates an ASCII grid by merging all bitboards.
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
        Displays the board with coordinates.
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
    
    def make_move(self, player: str, from_pos: int, to_pos: int):
        """
        Moves a piece from one position to another.
        """
        if player == "white":
            if(self.white_pawns & (1 << from_pos)): # Check if a white pawn is at the from_pos
                self.white_pawns = move_piece(self.white_pawns, from_pos, to_pos)
        elif player == "black":
            if(self.black_pawns & (1 << from_pos)): 
                self.black_pawns = move_piece(self.black_pawns, from_pos, to_pos) # Check if a black pawn is at the from_pos
        else:
            print("Invalid player")
