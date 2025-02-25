from .Game import Game

class GameConsole(Game):
    def __init__(self, size, blitz_mode, timer, ai_mode, ai_color):
        super().__init__(size, blitz_mode, timer, ai_mode, ai_color)

#loop UI
    def run(self):
        #self.print_game_state()
        print("Current player: ", self.current_player.color)
        while True:
            #self.display_board()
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
        - history for print the historical
        - sh for save the historical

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
            print("  history - Display the historical")
            print("  sh - Save the historical")
        elif self.is_manoury_format(command):
            xx, yy = map(int, command.split('-'))
            cur_pos = self.manoury_to_bit_position(xx)
            next_pos = self.manoury_to_bit_position(yy)
            if self.player_move(cur_pos, next_pos):
                cur_color_player = self.current_player.color
                if self.contest:
                    self.Board.display_board()
                    print("Closing the game.")
                    exit()
                self.Board.display_board()
                print(f"{cur_color_player} a joué : {xx} -> {yy}")
        elif command == "s":
            filename = input("Enter the name of the save file: ")
            save_history = input("Do you want to save the history? (y/n): ")
            if save_history == "y":
                self.save_game(filename, True)
            else:
                self.save_game(filename, False)
        elif command == "history":
            self.print_historical()
        elif command == "sh":
            filename = input("Enter the name of the save file: ")
            self.save_historical(filename)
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

