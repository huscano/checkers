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
        else:
            print(f"Unknown command: {command}")



if __name__ == "__main__":
    GameConsole()