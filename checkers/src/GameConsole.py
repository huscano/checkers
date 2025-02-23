from .Game import Game
from .Board import Board

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)

#loop UI
    def run(self):
        self.print_game_state()
        while True:
            #self.display_board()
            # self.Board.all_valid_moves("white", self.manoury_to_bit_position(33))
            # self.Board.all_valid_captures(self.current_player.color, self.Board.manoury_to_bit_position(33))
            self.Board.display_all_valid_moves(self.current_player.color)
            # print(f"{self.Board.explore_capture_paths(self.current_player.color, self.Board.manoury_to_bit_position(33))}")
            # self.Board.get_longest_capture_paths(self.current_player.color, self.Board.manoury_to_bit_position(33))
            command = input("Enter your command: ")
            self.process_command(command)

#interaction user
    def process_command(self, command):
        """
        Read and perform the command input by user

        Command accepted are :

        - q for quit the game
        - h for print the help
        - xx-yy two manoury number separate by '-' (Example '31-27')
        - s for save the game

        :param command: string representing the action that the user want to perform
        :type command: str
        """        
        if command == "q":
            print("Exiting the game.")
            exit()
        elif command == "h":
            print("Help:")
            print("  q  - Quit the game")
            print("  h - Display this help message")
            print("  xx-xx - Play a move")
            print("  s - Save the game")
        elif self.is_manoury_format(command):
            xx, yy = map(int, command.split('-'))
            cur_pos = self.Board.manoury_to_bit_position(xx)
            next_pos = self.Board.manoury_to_bit_position(yy)
            cur_color_player = self.current_player.color
            if self.player_move(cur_pos, next_pos):
                if self.contest:
                    self.Board.display_board()
                    print("Closing the game.")
                    exit()
                self.Board.display_board()
                print(f"{cur_color_player} played : {xx} -> {yy}")
            cur_color_player = self.current_player.color
            print(f"it's {cur_color_player}'s turn to play")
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
        """
        Use in process_command() function to know if the user input is a move that he want to perform

        :param command: string representing the action that the user want to perform
        :type command: str

        :return: True if the command is a Manoury_number-Manouty_number, False otherwise
        :rtype: bool
        """
        import re
        return re.match(r'^\d{2}-\d{2}$', command) is not None

    
    # def manoury_to_bit_position(self, manoury_number: int):
    #     """
    #     Converts a Manoury number (1 to (size*size)/2) to position in the bitboard (0 to size*size - 1).

    #     :param manoury_number: number between 1 to (size*size)/2
    #     :type manoury_number: int

    #     :return: Corresponding position in the bitboard.
    #     :rtype: int
    #     """
    #     if manoury_number < 1 or manoury_number > (self.Board.size*self.Board.size) / 2:
    #         print("The Manoury number must be between 1 and", (self.Board.size*self.Board.size) // 2)
    #         return
        
    #     # dynamic mapping calculation
    #     manoury_to_bit = {}
    #     current_manoury = 1
    #     total_cells = self.Board.size * self.Board.size  # Total cells in bitboard
        
    #     for row in range(self.Board.size):  # Route of lines
    #         for col in range(self.Board.size):  # Column traversal
    #             bit_position = total_cells - 1 - (row * self.Board.size + col)  # Position in the bitboard
    #             if (row + col) % 2 == 1:  # Black box only
    #                 if current_manoury <= 50:
    #                     manoury_to_bit[current_manoury] = bit_position
    #                     current_manoury += 1

    #     return manoury_to_bit[manoury_number]

if __name__ == "__main__":
    GameConsole()

