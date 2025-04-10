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
        board = Board()
        if (Bitboard.count_bits(board.black_pawns) + Bitboard.count_bits(board.white_pawns) + Bitboard.count_bits(board.black_queens) + Bitboard.count_bits(board.white_queens)) > board.size :
            self.heuristic = self.evaluate_board_simple 
        else :
            self.heuristic = self.evaluate_board_endgame
        self.time = 5
        self.is_ai = True
        return
    
    def print_player_info(self):
        print(Config._("AI Player %s with timer: %s") % (self.color, self.timer))
        return
    
    #ISH53/58/59
    #simple: Basé uniquement sur le matériel.
    #advanced: Combine matériel + contrôle du plateau + mobilité.
    def evaluate_board_simple(self, game):
        """Evaluate the board using a simple heuristic based on material.
        Hsimple = Wp * (pj - pa) + Wd * (dj - da)

        :param game: the game object
        :type game: Game
        :return: the heuristic value of the board
        :rtype: int
        """        
        from .Game import Game
        end_game = game.check_end_game()
        if end_game == "draw":
            return 0
        elif end_game == self.color:
            return 1000
        elif end_game == self.opponent_color():
            return -1000
        
        Wp = 1  
        Wd = 3  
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
        """Evaluate the board using an advanced heuristic based on material, control, and mobility.
        Hadvanced = Wp * (pj - pa) + Wd * (dj - da) + Wc * (cj - ca) + Wm * (mj - ma)

        :param game: the game object
        :type game: Game
        :return: the heuristic value of the board
        :rtype: int
        """        
        from .Game import Game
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

    #ISH59
    def evaluate_board_endgame(self, game):
        """Evaluate the board in the endgame phase with a specific heuristic.

        The heuristic considers:
        - Material (higher weight for queens)
        - Pawns close to promotion
        - Mobility (penalizing isolated pieces)
        - Restricting opponent's moves

        :param game: the game object
        :type game: Game
        :return: the heuristic value of the board
        :rtype: int
        """
        from .Game import Game
        end_game = game.check_end_game()
        if end_game == "draw":
            return 0
        elif end_game == self.color:
            return 1000
        elif end_game == self.opponent_color():
            return -1000

        # Poids ajustés endgame
        Wp = 1       
        Wd = 5       
        Wm = 2      
        Wpi = -1      
        Wp_adv = 3  

        board = game.Board
        my_color = self.color
        opponent_color = self.opponent_color()

        if my_color == "black":
            my_pawns = Bitboard.count_bits(board.black_pawns)
            my_queens = Bitboard.count_bits(board.black_queens)
            opponent_pawns = Bitboard.count_bits(board.white_pawns)
            opponent_queens = Bitboard.count_bits(board.white_queens)

            my_mobility = len(board.legal_moves("black"))
            opponent_mobility = len(board.legal_moves("white"))

            my_isolated_pawns = board.count_isolated_pawns("black")
            opponent_isolated_pawns = board.count_isolated_pawns("white")

            my_promotion_advance = board.pawns_near_promotion("black")
            opponent_promotion_advance = board.pawns_near_promotion("white")

        else:
            my_pawns = Bitboard.count_bits(board.white_pawns)
            my_queens = Bitboard.count_bits(board.white_queens)
            opponent_pawns = Bitboard.count_bits(board.black_pawns)
            opponent_queens = Bitboard.count_bits(board.black_queens)

            my_mobility = len(board.legal_moves("white"))
            opponent_mobility = len(board.legal_moves("black"))

            my_isolated_pawns = board.count_isolated_pawns("white")
            opponent_isolated_pawns = board.count_isolated_pawns("black")

            my_promotion_advance = board.pawns_near_promotion("white")
            opponent_promotion_advance = board.pawns_near_promotion("black")

        Hendgame = (Wp * (my_pawns - opponent_pawns) +
                    Wd * (my_queens - opponent_queens) +
                    Wm * (my_mobility - opponent_mobility) +
                    Wpi * (my_isolated_pawns - opponent_isolated_pawns) +
                    Wp_adv * (my_promotion_advance - opponent_promotion_advance))

        return Hendgame

    

    def minimax(self, game, depth, maximizing_player):
        """The minimax algorithm 

        :param game: the game object
        :type game: Game
        :param depth: the depth of the search
        :type depth: int
        :param maximizing_player: True if the current player is the maximizing player, False otherwise
        :type maximizing_player: bool
        :return: the best value if the current player is the maximizing player, or the worst value if the current player is the minimizing player
        :rtype: int
        """        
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
        """Get the best move using the minimax algorithm
        
        :param game: the game object
        :type game: Game
        :return: the best move recommended by the algorithm
        :rtype: list
        """
        from .Game import Game
        best_move = []
        best_value = float('-inf')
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

    def alphabeta(self, game, depth, alpha, beta, maximizing_player):
        """The alpha-beta pruning algorithm
        :param game: the game object
        :type game: Game
        :param depth: the depth of the search
        :type depth: int
        :param alpha: the best value that the maximizer currently can guarantee at that level or above
        :type alpha: int
        :param beta: the best value that the minimizer currently can guarantee at that level or above
        :type beta: int
        :param maximizing_player: True if the current player is the maximizing player, False otherwise
        :type maximizing_player: bool
        :return: the best value if the current player is the maximizing player, or the worst value if the current player is the minimizing player
        :rtype: int
        """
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
        """Get the best move using the alpha-beta pruning algorithm
        :param game: the game object
        :type game: Game
        :return: the best move recommended by the algorithm
        :rtype: list
        """
        from .Game import Game
        best_move = []
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        for move, _ in game.Board.legal_moves(self.color):
            game.player_move(move[0], move[-1])
            move_value = self.alphabeta(game, self.depth - 1, alpha, beta, False)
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
    
    def set_ai_mode(self, mode: str):
        """Set the AI mode for the player.
        :param mode: the AI mode to set
        :type mode: str
        """
        if mode == "ab":
            self.mode = self.get_best_move_with_alphabeta
        elif mode == "minimax":
            self.mode = self.get_best_move
        elif mode == "mcts":
            pass

    def set_ai_heuristic(self, heuristic: str):
        """Set the heuristic for the AI player.
        :param heuristic: the heuristic to set
        :type heuristic: str
        """
        if heuristic == "simple":
            self.heuristic = self.evaluate_board_simple
        if heuristic == "advanced":
            self.heuristic = self.evaluate_board_advanced
        if heuristic == "endgame":
            self.heuristic = self.evaluate_board_endgame

    def set_ai_depth(self, depth: int):
        """Set the depth for the AI player.
        :param depth: the depth to set
        :type depth: int
        """
        self.depth = depth
        
        
