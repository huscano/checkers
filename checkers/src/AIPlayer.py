import gettext
from .Player import Player

class AIPlayer(Player):
    def __init__(self, color, timer):
        super().__init__(color, timer)
        is_ai = True
        return
    
    def print_player_info(self):
        print(_("AI Player %s with timer: %s") % (self.color, self.timer))
        return