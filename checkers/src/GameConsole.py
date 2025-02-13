from Game import Game
from Board import Board

class GameConsole(Game):
    def __init__(self):
        super().__init__()
        self.board = Board()
        self.run()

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
            cur_pos = manoury_to_bit_position(self, xx)
            next_pos = manoury_to_bit_position(self, yy)
            self.make_move(self, self.currentplayer.color, cur_pos, next_pos)
            print("Coup joué : %d -> %d", (cur_pos, next_pos))
        else:
            print(f"Unknown command: {command}")

    #check si la commande est un coup a jouer
    def is_manoury_format(self, command):
        import re
        return re.match(r'^\d{2}-\d{2}$', command) is not None

if __name__ == "__main__":
    GameConsole()