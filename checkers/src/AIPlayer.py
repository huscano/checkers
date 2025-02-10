from .Player import Player

class AIPlayer(Player):
    def __init__(self, color, timer):
        super().__init__(color, timer)
        is_ai = True
        return
    
    def print_player_info(self):
        print(f"AI Player {self.color} with timer: {self.timer}")
        return