from .Game import Game
from .Board import Board

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)

#loop UI
    def run(self):
        while True:
            #self.display_board()
            command = input("Enter your command: ")
            self.process_command(command)

#interaction user
    def process_command(self, command):
        if command == "q":
            print("Exiting the game.")
            exit()
        elif command == "h":
            print("Help:")
            print("  q  - Quit the game")
            print("  h - Display this help message")
        elif self.is_manoury_format(command):
            xx, yy = map(int, command.split('-'))
            cur_pos = self.manoury_to_bit_position(xx)
            next_pos = self.manoury_to_bit_position(yy)
            self.Board.make_move("black", cur_pos, next_pos)
            print("Coup joué : %d -> %d", (cur_pos, next_pos))
            self.Board.display_board()
        elif command == "s":
            filename = input("Enter the name of the save file: ")
            save_history = input("Do you want to save the history? (y/n): ")
            if save_history == "y":
                self.save_game(filename, True)
            else:
                self.save_game(filename, False)
        else:
            print(f"Unknown command: {command}")

    #check si la commande est un coup a jouer
    def is_manoury_format(self, command):
        import re
        return re.match(r'^\d{2}-\d{2}$', command) is not None

    
    def manoury_to_bit_position(self, manoury_number):
        """
        Converts a Manoury number (1-50) to position in the bitboard (0 to size*size - 1).

        Args:
            manoury_number (int): Number in Manoury notation (1-50).

        Returns:
            int: Corresponding position in the bitboard.
        """
        if manoury_number < 1 or manoury_number > (self.Board.size*self.Board.size) / 2:
            print("The Manoury number must be between 1 and", (self.Board.size*self.Board.size) // 2)
            return
        
        # dynamic mapping calculation
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.Board.size * self.Board.size  # Total cells in bitboard
        
        for row in range(self.Board.size):  # Route of lines
            for col in range(self.Board.size):  # Column traversal
                bit_position = total_cells - 1 - (row * self.Board.size + col)  # Position in the bitboard
                if (row + col) % 2 == 1:  # Black box only
                    if current_manoury <= 50:
                        manoury_to_bit[current_manoury] = bit_position
                        current_manoury += 1

        return manoury_to_bit[manoury_number]

if __name__ == "__main__":
    GameConsole()

