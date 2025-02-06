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
#        elif command == "resign":
#            print("Game Over, Opponent Has Won !!")
        else:
            print(f"Unknown command: {command}")

        #AJOUTER LES INTERACTIONS DE DEPLACEMENT DE PION ??


#Fin gain/perte si :
#   - abandon -> resign dans process_command
#   - peut plus bouger
#   - plus de pion
#   - Plus de temps si blitz mode
#Fin egal si :
#   - 3 fois la meme position
#   - 25 coup sans prise/déplacement pion
#   - 3 pièce(dont au moins une dame) contre 1 pièce
#def check_end_game(self):
#        if self.no_more_moves():
#            print("Game Over!")
#            print("Result: No more moves possible")
#            return True
#        if self.no_more_pieces():
#            print("Game Over!")
#            print("Result: No more pieces")
#            return True
#        if self.threefold_repetition():
#            print("Game Over!")
#            print("Result: Draw by threefold repetition")
#            return True
#        if self.fifty_move_rule():
#            print("Game Over!")
#            print("Result: Draw by fifty-move rule")
#            return True
#        if self.insufficient_material():
#            print("Game Over!")
#            print("Result: Draw by insufficient material")
#            return True
#        
#        #ONLY BLITZ MODE
#        if self.no_more_time():
#            print("Game Over!")
#            print("Result: Draw by No more time")
#            return True
#        return False
#
#
#def no_more_moves(self):
#        return False
#
#def no_more_pieces(self):
#        return False
#
#def threefold_repetition(self):
#        return False
#
#def fifty_move_rule(self):
#        return False
#
#def insufficient_material(self):
#        return False
#
##ONLY BLITZ MODE
#def no_more_time(self):
#        return False



if __name__ == "__main__":
    GameConsole()