from .Player import Player
from .Board import Board





class AIPlayer(Player):
    def __init__(self, color, timer):
        super().__init__(color, timer)
        self.mode = self.minimax
        self.depth = 3     #ISH57
        self.heuristic = "simple"
        self.time = 5
        self.is_ai = True
        return
    
    def print_player_info(self):
        print(f"AI Player {self.color} with timer: {self.timer}")
        return
    


        
    #ISH53/58/59
    #Différentes heuristiques en option (Voir txt.txt):
    #simple: Basé uniquement sur le matériel.
    #advanced: Combine matériel + contrôle du plateau + mobilité.
    #aggressive: Priorité aux prises et à la mobilité.
    #defensive: Favorise la protection des pions.
    def evaluate_board_simple(self, board):
        # Implementer Heuristic
        pass

    def evaluate_board_advanced(self, board):
        # Implementer Heuristic
        pass

    def evaluate_board_aggressive(self, board):
        # Implementer Heuristic
        pass

    def evaluate_board_defensive(self, board):
        # Implementer Heuristic
        pass

    #ISH59
    #detecter si on est en fin de partie
    #Definir critère spéciaux
    def evaluate_board_endgame(self, board):
        # Implementer Heuristic
        pass
    



    #ISH54
    def minimax(self, game, depth, maximizing_player):
        from .Game import Game   
        if depth == 0 or game.check_end_game():
            return self.evaluate_board(game.board)
        
        if maximizing_player:
            max_eval = float('-inf')
            for move, _ in game.Board.legal_moves(self.color):
                game.player_move(move[0], move[-1])
                eval = self.minimax(game, depth - 1, False)
                game.undo()
                max_eval = max(max_eval, eval)
            return max_eval
        else:
            min_eval = float('inf')
            for move, _ in game.Board.legal_moves(game.current_player.color):
                game.player_move(move[0], move[-1])
                eval = self.minimax(game, depth - 1, True)
                game.undo()
                min_eval = min(min_eval, eval)
            return min_eval

    def get_best_move(self, game, depth):
        from .Game import Game
        best_move = None
        best_value = float('-inf')
        for move, _ in game.Board.legal_moves(self.color):
            game.player_move(move[0], move[-1])
            move_value = self.minimax(game, depth - 1, False)
            game.undo()
            if move_value > best_value:
                best_value = move_value
                best_move = move
        return best_move

    


    #ISH55
    def alphabeta(self, game, depth, alpha, beta, maximizing_player):
        from .Game import Game
        if depth == 0 or game.check_end_game():
            return self.evaluate_board(game.Board)
        
        if maximizing_player:
            max_eval = float('-inf')
            for move, _ in game.Board.legal_moves(self.color):
                game.player_move(move[0], move[-1])
                eval = self.alphabeta(game, depth - 1, alpha, beta, False)
                game.undo()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move, _ in game.Board.legal_moves(self.opponent_color()):
                game.player_move(move[0], move[-1])
                eval = self.alphabeta(game, depth - 1, alpha, beta, True)
                game.undo()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    def get_best_move_with_alphabeta(self, game, depth):
        from .Game import Game
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        for move, _ in game.Board.legal_moves(self.color):
            game.player_move(move[0], move[-1])
            move_value = self.alphabeta(game, depth - 1, alpha, beta, False)
            game.undo()
            if move_value > best_value:
                best_value = move_value
                best_move = move
        return best_move
    



    def set_ai_mode(self, mode: str):
        if mode == "ab":
            self.mode = self.alphabeta
        elif mode == "mcts":
            #TODO
            return

    def set_heuristic(self, heuristic: str):
        if heuristic == "simple":
            self.heuristic = self.evaluate_board_simple
        if heuristic == "advanced":
            self.heuristic = self.evaluate_board_advanced
        if heuristic == "aggressive":
            self.heuristic = self.evaluate_board_aggressive
        if heuristic == "defensive":
            self.heuristic = self.evaluate_board_defensive
        if heuristic == "endgame":
            self.heuristic = self.evaluate_board_endgame
        