import random
from .bitboard import Bitboard
import gettext
from .Player import Player
from .Board import Board
from .Config import Config

class AIPlayer(Player):
    def __init__(self, color, timer):
        super().__init__(color, timer)
        self.mode = self.get_best_move
        self.depth = 3     #ISH57
        self.heuristic = self.evaluate_board_simple
        self.time = 5
        self.is_ai = True
        return
    
    def print_player_info(self):
        print(Config._("AI Player %s with timer: %s") % (self.color, self.timer))
        return
    
    #ISH53/58/59
    #Différentes heuristiques en option (Voir txt.txt):
    #simple: Basé uniquement sur le matériel.
    #advanced: Combine matériel + contrôle du plateau + mobilité.
    #aggressive: Priorité aux prises et à la mobilité.
    #defensive: Favorise la protection des pions.
    def evaluate_board_simple(self, game):
        from .Game import Game
        """
        Évalue le plateau en fonction de la différence de pièces entre l'IA et l'adversaire.
        Hsimple = Wp * (pj - pa) + Wd * (dj - da)
        """
        end_game = game.check_end_game()
        if end_game == "draw":
            return 0
        elif end_game == self.color:
            return 1000
        elif end_game == self.opponent_color():
            return -1000
        
        Wp = 1  # Poids des pions
        Wd = 3  # Poids des dames
        board = game.Board
        if self.color == "black":
            my_pawns = Bitboard.count_bits(board.black_pawns)
            my_queens = Bitboard.count_bits(board.black_queens)
            opponent_pawns = Bitboard.count_bits(board.white_pawns)
            opponent_queens = Bitboard.count_bits(board.white_queens)
        else:
            my_pawns = Bitboard.count_bits(board.white_pawns)
            my_queens = Bitboard.count_bits(board.white_queens)
            opponent_pawns = Bitboard.count_bits(board.black_pawns)
            opponent_queens = Bitboard.count_bits(board.black_queens)

        Hsimple = Wp * (my_pawns - opponent_pawns) + Wd * (my_queens - opponent_queens)
        return Hsimple

    def evaluate_board_advanced(self, game):
        from .Game import Game
        """
        Évalue le plateau en combinant matériel, contrôle du plateau et mobilité.
        Hadvanced = Wp * (pj - pa) + Wd * (dj - da) + Wc * (cj - ca) + Wm * (mj - ma)
        """
        end_game = game.check_end_game()
        if end_game == "draw":
            return 0
        elif end_game == self.color:
            return 1000
        elif end_game == self.opponent_color():
            return -1000
        
        Wp = 1   
        Wd = 3   
        Wc = 0.5 
        Wm = 0.5 

        #materiel
        if self.color == "black":
            pj = Bitboard.count_bits(game.Board.black_pawns)
            dj = Bitboard.count_bits(game.Board.black_queens)
            pa = Bitboard.count_bits(game.Board.white_pawns)
            da = Bitboard.count_bits(game.Board.white_queens)
        else:
            pj = Bitboard.count_bits(game.Board.white_pawns)
            dj = Bitboard.count_bits(game.Board.white_queens)
            pa = Bitboard.count_bits(game.Board.black_pawns)
            da = Bitboard.count_bits(game.Board.black_queens)
        #control
        cj = game.Board.control_score(self.color)
        ca = game.Board.control_score(self.opponent_color())

        #mobilité
        mj = len(game.Board.legal_moves(self.color))
        ma = len(game.Board.legal_moves(self.opponent_color()))

        Hadvanced = Wp * (pj - pa) + Wd * (dj - da) + Wc * (cj - ca) + Wm * (mj - ma)
        return Hadvanced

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
        if depth == 0 or game.check_end_game() is not None:
            return self.heuristic(game)
        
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
            for move, _ in game.Board.legal_moves(self.opponent_color()):
                game.player_move(move[0], move[-1])
                eval = self.minimax(game, depth - 1, True)
                game.undo()
                min_eval = min(min_eval, eval)
            return min_eval

    def get_best_move(self, game):
        from .Game import Game
        best_move = []
        best_value = float('-inf')
        legal_moves = game.Board.legal_moves(self.color)
        for move, _ in game.Board.legal_moves(self.color):
            game.player_move(move[0], move[-1])
            move_value = self.minimax(game, self.depth - 1, False)
            game.undo()
            if move_value > best_value:
                best_value = move_value
                best_move = [move]
            elif move_value == best_value:
                best_move.append(move)

        # If there are multiple best moves, choose one randomly
        # to add some variability to the AI's playstyle
        if best_move:
            return random.choice(best_move)
            
        return best_move

    


    #ISH55
    def alphabeta(self, game, depth, alpha, beta, maximizing_player):
        from .Game import Game
        if depth == 0 or game.check_end_game() is not None:
            return self.heuristic(game)
        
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

    def get_best_move_with_alphabeta(self, game):
        from .Game import Game
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        for move, _ in game.Board.legal_moves(self.color):
            game.player_move(move[0], move[-1])
            move_value = self.alphabeta(game, self.depth - 1, alpha, beta, False)
            game.undo()
            if move_value > best_value:
                best_value = move_value
                best_move = move
        return best_move
    



    def set_ai_mode(self, mode: str):
        if mode == "ab":
            self.mode = self.get_best_move_with_alphabeta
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
        
        
