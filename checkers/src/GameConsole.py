from .Game import Game
from .Board import Board

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)

#loop UI
    def run(self):
        self.print_game_state()
        while True:
            
            print(f"\n🎯 {self.current_player.color.upper()}, It's your turn to play")
            
            is_capture = self.Board.display_all_valid_moves(self.current_player.color, silent=True)

            if is_capture != 0 :
                print("\n🛑 Capture required !")
                print("💡 You have two choices :")
                print("   - 📍 Enter the final finish position of a chained capture. \n      ex : Piece in 27 : \n            Possible captures  : [27, 18, 9, 2]  -> 27-2")
                print("   - 🔁 Enter each capture one by one starting with the first one. \n     ex : Piece in 27 : \n            Possible capture  : [27, 18, 9, 2] \n            first 27-18\n            then 18-09\n            ...\n            until the last one 09-02")
                print("⚠️ Attention : If an additional capture is possible after the first, you should continue.\n")

            # Afficher les coups et prises possibles
            self.Board.display_all_valid_moves(self.current_player.color)
            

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
    
if __name__ == "__main__":
    GameConsole()

